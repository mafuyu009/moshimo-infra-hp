import React from 'react';
import { AbsoluteFill, Audio, Composition, OffthreadVideo, continueRender, delayRender, interpolate, registerRoot, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import type { Caption } from '@remotion/captions';
import captions from '../../audio/captions.json';

const font = delayRender('font');
new FontFace('Arch', `url(${staticFile('archivo.woff2')})`, { weight: '100 900', stretch: '62% 125%' }).load().then((f) => { document.fonts.add(f); continueRender(font); });

const pages = (captions as Caption[]).reduce<Caption[][]>((a, c) => { a[a.length - 1].push(c); if (c.pageBreakAfter) a.push([]); return a; }, [[]]).filter((p) => p.length);

const Line: React.FC<{ words: Caption[]; ms: number }> = ({ words, ms }) => {
  const end = words[words.length - 1].endMs + 260;
  if (ms < words[0].startMs - 100 || ms > end) return null;
  const out = interpolate(ms, [end - 160, end], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div style={{ position: 'absolute', left: 90, right: 90, top: 1342, textAlign: 'center', opacity: out, fontFamily: 'Arch', fontStretch: '108%', fontWeight: 520, fontSize: 52, lineHeight: 1.2, color: '#fff', textShadow: '0 0 22px rgba(0,0,0,.75), 0 2px 6px rgba(0,0,0,.6)', whiteSpace: 'pre-wrap' }}>
      {words.map((w, i) => <span key={i} style={{ opacity: interpolate(ms, [w.startMs - 90, w.startMs + 30], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) }}>{w.text}</span>)}
    </div>
  );
};

// The first line is already on screen as "66 MILLION YEARS AGO", so only lines two to four are captioned.
const English: React.FC = () => {
  const ms = (useCurrentFrame() / useVideoConfig().fps) * 1000;
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <OffthreadVideo src={staticFile('picture.mp4')} muted />
      <Audio src={staticFile('mix_english.wav')} />
      {pages.slice(1).map((p, i) => <Line key={i} words={p} ms={ms} />)}
    </AbsoluteFill>
  );
};
registerRoot(() => <Composition id="English" component={English} durationInFrames={300} fps={30} width={1080} height={1920} />);
