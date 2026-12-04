import {renderPitchProof} from '../../production/assets/sliding-pitch.mjs';

export function renderShot(g, id, progress, {t}) {
  return renderPitchProof(g, t);
}
