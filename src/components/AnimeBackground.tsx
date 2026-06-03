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
  const [prevIndex, setPrevIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setPrevIndex(index);
      setVisible(false);
      setTimeout(() => {
        setIndex((i) => (i + 1) % bgList.length);
        setVisible(true);
      }, 2000);
    }, 8000);
    return () => clearInterval(timer);
  }, [index, bgList.length]);

  return (
    <>
      <div
        className="anime-bg"
        style={{ backgroundImage: `url(${bgList[prevIndex]})`, opacity: visible ? 0 : 1 }}
      />
      <div
        className="anime-bg"
        style={{ backgroundImage: `url(${bgList[index]})`, opacity: visible ? 1 : 0 }}
      />
    </>
  );
}
