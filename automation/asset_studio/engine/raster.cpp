// Orthographic z-buffer rasteriser. UVs interpolate affinely in this projection.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <vector>

namespace {
constexpr float depthEpsilon = 2e-7f;

struct Fragment {
    uint32_t pixel;
    float depth;
    std::array<uint8_t,4> colour;
};

inline int texel(float coordinate, int size, bool clamp) {
    coordinate = clamp ? std::clamp(coordinate,0.f,1.f) : coordinate-std::floor(coordinate);
    return std::min(int(coordinate*size),size-1);
}

uint8_t channel(float v) {
    return uint8_t(std::clamp(std::round(v),0.f,255.f));
}

// Source-over compositing in front of the nearest opaque surface. Most Kenney
// models have no intermediate-alpha texels and never allocate this array.
void composite(std::vector<Fragment>& translucent, std::vector<float>& depth, uint8_t* rgba) {
    if (translucent.empty()) return;
    std::stable_sort(translucent.begin(),translucent.end(),[](const Fragment& a,const Fragment& b){
        return a.pixel!=b.pixel ? a.pixel<b.pixel : a.depth>b.depth;
    });
    for (size_t i=0;i<translucent.size();) {
        const uint32_t pixel=translucent[i].pixel;
        const float opaqueDepth=depth[pixel];
        float last=std::numeric_limits<float>::infinity(),through=1.f;
        float colour[3]={0,0,0};
        while(i<translucent.size() && translucent[i].pixel==pixel) {
            const Fragment& part=translucent[i++];
            if(part.depth<=opaqueDepth+depthEpsilon || last-part.depth<=depthEpsilon || through<.0001f) continue;
            last=part.depth;
            const float alpha=part.colour[3]/255.f;
            for(int band=0;band<3;band++) colour[band]+=part.colour[band]*alpha*through;
            through*=1.f-alpha;
        }
        if(through==1.f) continue;
        auto* out=rgba+size_t(pixel)*4;
        const float backAlpha=out[3]/255.f;
        const float alpha=1.f-through*(1.f-backAlpha);
        for(int band=0;band<3;band++) out[band]=channel((colour[band]+through*backAlpha*out[band])/alpha);
        out[3]=channel(255.f*alpha);
    }
}
}

extern "C" void paint_uv(int n,int count,const float* triangles,const int32_t* maps,
                         const int32_t* descriptors,const uint8_t* atlas,uint8_t* rgba) {
    const size_t size=size_t(n)*n;
    std::vector<float> depth(size,-std::numeric_limits<float>::infinity());
    std::vector<Fragment> translucent;
    std::array<float,256> lightCurve{};
    for(int c=0;c<256;c++) lightCurve[c]=std::pow(c/255.f,.95f);
    for(int i=0;i<count;++i) {
        const float *a=triangles+i*24,*b=a+8,*c=b+8;
        const float det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);
        if(std::abs(det)<.0001f) continue;
        const float invDet=1.f/det;
        const int xmin=std::max(0,int(std::floor(std::min({a[0],b[0],c[0]}))));
        const int xmax=std::min(n-1,int(std::ceil(std::max({a[0],b[0],c[0]}))));
        const int ymin=std::max(0,int(std::floor(std::min({a[1],b[1],c[1]}))));
        const int ymax=std::min(n-1,int(std::ceil(std::max({a[1],b[1],c[1]}))));
        const int32_t* desc=maps[i]<0 ? nullptr : descriptors+4*maps[i];
        for(int y=ymin;y<=ymax;++y) {
            for(int x=xmin;x<=xmax;++x) {
                const float px=x+.5f-c[0],py=y+.5f-c[1];
                const float u=((b[1]-c[1])*px+(c[0]-b[0])*py)*invDet;
                const float v=((c[1]-a[1])*px+(a[0]-c[0])*py)*invDet;
                const float w=1-u-v;
                if(u<-.00001f||v<-.00001f||w<-.00001f) continue;
                const float z=u*a[2]+v*b[2]+w*c[2];
                const size_t index=size_t(y)*n+x;
                if(z<=depth[index]+depthEpsilon) continue;
                const uint8_t* sample=nullptr;
                if(desc) {
                    const int tx=texel(u*a[6]+v*b[6]+w*c[6],desc[1],desc[3]!=0);
                    const int ty=desc[2]-1-texel(u*a[7]+v*b[7]+w*c[7],desc[2],desc[3]!=0);
                    sample=atlas+desc[0]+4*(size_t(ty)*desc[1]+tx);
                    if(sample[3]==0) continue; // Holes must never write depth.
                }
                std::array<uint8_t,4> colour;
                for(int band=0;band<3;++band) {
                    const float shade=u*a[band+3]+v*b[band+3]+w*c[band+3];
                    colour[band]=channel(sample ? shade*lightCurve[sample[band]] : shade);
                }
                colour[3]=sample ? sample[3] : 255;
                if(colour[3]<255) {
                    translucent.push_back({uint32_t(index),z,colour});
                } else {
                    depth[index]=z;
                    std::copy(colour.begin(),colour.end(),rgba+index*4);
                }
            }
        }
    }
    // Ambient occlusion applies to solid geometry. A partly transparent edge
    // does not darken the background through its transparent coverage.
    const int d=std::max(2,n/160), near=std::max(1,n/450);
    const int offsets[][2]={{d,0},{-d,0},{0,d},{0,-d},{near,near},{-near,near},{near,-near},{-near,-near}};
    for(int y=d;y<n-d;++y) for(int x=d;x<n-d;++x){
        const auto idx=size_t(y)*n+x;
        if(!std::isfinite(depth[idx])) continue;
        float occlusion=0;
        for(const auto &offset:offsets){
            const float delta=depth[size_t(y+offset[1])*n+x+offset[0]]-depth[idx];
            if(delta>.008f && delta<.23f) occlusion+=std::min(1.f,delta/.035f)*std::max(0.f,1.f-delta/.23f);
        }
        const float factor=1-.022f*occlusion;
        for(int c=0;c<3;c++) rgba[idx*4+c]=uint8_t(std::round(rgba[idx*4+c]*factor));
    }
    composite(translucent,depth,rgba);
}
