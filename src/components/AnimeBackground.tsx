'use client';
import { useState, useEffect } from 'react';

const defaultImages = [
  '/images/bg1.svg',
  '/images/bg2.svg',
  '/images/bg3.svg',
  '/images/bg4.svg',
  '/images/bg5.svg',
];

export default function AnimeBackground({ images }: { images?: string[] }) {
  const bgList = images && images.length > 0 ? images : defaultImages;
  const [index, setIndex] = useState(0);
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    const timer = setInterval(() => {
      setVisible(false);
      setTimeout(() => {
        setIndex((i) => (i + 1) % bgList.length);
        setVisible(true);
      }, 1500);
    }, 7000);
    return () => clearInterval(timer);
  }, [bgList.length]);

  const prevIndex = (index - 1 + bgList.length) % bgList.length;

  return (
    <>
      <div className="anime-bg" style={{ backgroundImage: 'url(' + bgList[prevIndex] + ')', opacity: visible ? 0 : 1 }} />
      <div className="anime-bg" style={{ backgroundImage: 'url(' + bgList[index] + ')', opacity: visible ? 1 : 0 }} />
      <div className="anime-overlay" />
      <div className="particles">
        {Array.from({ length: 20 }, (_, i) => (
          <div key={i} className="particle" style={{
            left: ((i * 137 + 50) % 100) + '%',
            width: ((i % 5) + 2) + 'px',
            height: ((i % 5) + 2) + 'px',
            animationDelay: (i * 0.7) + 's',
            animationDuration: (12 + (i % 5) * 2) + 's',
          }} />
        ))}
      </div>
    </>
  );
}
