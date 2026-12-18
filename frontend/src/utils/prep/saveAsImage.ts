const PIXEL_RATIO = 2;

const SKIPPED_STYLES = new Set(['height', 'block-size']);

const trimBottom = (canvas: HTMLCanvasElement) => {
  const { width, height } = canvas;
  const pixels = canvas.getContext('2d')?.getImageData(0, 0, width, height).data;
  if (!pixels) return canvas;

  const lastRow = (height - 1) * width * 4;
  const isBlankRow = (y: number) => {
    for (let x = 0; x < width * 4; x += 4) {
      const index = y * width * 4 + x;
      for (let channel = 0; channel < 3; channel += 1) {
        if (Math.abs(pixels[index + channel] - pixels[lastRow + channel]) > 3) return false;
      }
    }
    return true;
  };

  let bottom = height - 1;
  while (bottom > 0 && isBlankRow(bottom)) bottom -= 1;

  const trimmed = document.createElement('canvas');
  trimmed.width = width;
  trimmed.height = Math.min(height, bottom + 8 * PIXEL_RATIO);
  trimmed.getContext('2d')?.drawImage(canvas, 0, 0);
  return trimmed;
};

export const saveAsImage = async (element: HTMLElement, fileName = '메모.png') => {
  const { toCanvas } = await import('html-to-image');
  const canvas = await toCanvas(element, {
    pixelRatio: PIXEL_RATIO,
    backgroundColor: getComputedStyle(document.body).backgroundColor,
    includeStyleProperties: Array.from(getComputedStyle(element)).filter((name) => !SKIPPED_STYLES.has(name)),
  });
  const blob = await new Promise<Blob | null>((resolve) => trimBottom(canvas).toBlob(resolve, 'image/png'));
  if (!blob) throw new Error('image is empty');

  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = fileName;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
};
