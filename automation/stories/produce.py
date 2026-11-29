"""Produce one pilot or use the installed n8n writer for a new directed variation."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from render import run, lines

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / 'paper_shorts'))
from release import save, submit, refresh

def generate(template, brief, slug):
    from autonomous import execute_node
    roles = sorted({r for r, _, _ in template['beats']})
    shots = sorted({s for _, s, _ in template['beats']})
    direction = ('Write a six-beat human story about sleep aboard the ISS. Use only the supplied factual basis. '
                 'Introduce no other factual claims. ' if template['set']=='orbit' else
                 'Write an original fictional dialogue in a literal-minded cafe. Set up a misunderstanding, escalate it and end on a short punchline. ')
    instruction = direction + ('Return JSON with title (max 20 characters), caption, and beats. Each beat is an array '
        '[speaker, shot, spoken line]. Choose only supplied speakers and shots. Keep lines under 17 words. '
        'Use the prop vocabulary of the sample, match props to dialogue, and give the new episode its own story.')
    node = {'name':'Direct story','type':'n8n-nodes-base.executeWorkflow','typeVersion':1,'position':[440,0],
            'parameters':{'mode':'once','source':'database','workflowId':'MbAi01FreeWriter01',
                          'options':{'waitForSubWorkflow':True}}}
    request={'brief':brief,'speakers':roles,'shots':shots,'sample':template,
             'factual_basis':'On the ISS, astronauts can sleep in a bag secured to a wall so they do not float away.' if template['set']=='orbit' else ''}
    result=execute_node('w10StoryDirector01',node,{'system':instruction,'user':json.dumps(request),
        'max_tokens':1100,'response_kind':'json','temperature':0.6,'context':{'workflow':'Storytelling experiment'}})
    raw=result.get('content') or result['choices'][0]['message']['content']
    draft=json.loads(re.sub(r'^\x60{3}(?:json)?\s*|\s*\x60{3}$','',raw.strip()))
    if not (3<=len(draft['beats'])<=12 and 1<=len(draft['title'])<=20 and 1<=len(draft['caption'])<=450):
        raise ValueError('Invalid episode structure')
    for role,shot,line in draft['beats']:
        if role not in roles or shot not in shots or not line.strip() or len(lines(line,425))>4:
            raise ValueError('Unrenderable beat')
    return dict(template,slug=slug,**{k:draft[k] for k in ('title','caption','beats')})

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('pilot',choices=['bedtime-in-orbit','the-flat-white'])
    parser.add_argument('root',type=Path)
    parser.add_argument('--brief',default='')
    parser.add_argument('--episode-id',default='')
    parser.add_argument('--publish',action='store_true')
    args=parser.parse_args()
    slug=args.episode_id or args.pilot
    if not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',slug) or bool(args.brief)!=bool(args.episode_id) or (args.brief and slug in ('bedtime-in-orbit','the-flat-white')):
        raise ValueError('A new brief needs a unique lowercase episode ID')
    ep=next(e for e in json.loads((BASE/'pilots.json').read_text()) if e['slug']==args.pilot)
    job=args.root/slug
    job.mkdir(parents=True,exist_ok=True)
    brief={'pilot':args.pilot,'brief':args.brief}
    if (job/'brief.json').exists() and json.loads((job/'brief.json').read_text())!=brief:
        raise ValueError('Episode ID already used for another brief')
    save(job/'brief.json',brief)
    script=job/'script.json'
    if not script.exists():
        save(script,generate(ep,args.brief,slug) if args.brief else ep)
    ep=json.loads(script.read_text())
    movie=job/'episode.mp4'
    if not movie.exists():
        tmp=job/'rendering.mp4'
        run(ep,tmp)
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(tmp),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
        tmp.replace(movie)
    if args.publish:
        channel=os.environ['STORY_CHANNEL_ID']
        if not channel.strip(): raise ValueError('Set the storytelling destination first')
        plan={'slug':slug,'subject':ep['title'],'hook':ep['caption'].split('#')[0].strip(),
              'hashtags':re.findall(r'#(\w+)',ep['caption']),'scenes':[{'answer':b[2]} for b in ep['beats']]}
        receipt=job/'buffer.json'
        if receipt.exists() and json.loads(receipt.read_text())['channel']!=channel:
            raise ValueError('A different channel already owns this episode receipt')
        submit(job,plan,channel)
        refresh(job)
        print(receipt.read_text())
if __name__=='__main__':
    main()
