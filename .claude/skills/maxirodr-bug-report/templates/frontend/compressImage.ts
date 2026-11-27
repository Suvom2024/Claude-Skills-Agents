/**
 * Compress an image file using the Canvas API.
 *
 * Designed for phone camera images (5-15MB) that need to fit under
 * server upload limits (typically 2-5MB).
 *
 * - Skips files already under 1MB
 * - Resizes to maxWidth maintaining aspect ratio
 * - Outputs JPEG at configurable quality
 *
 * Usage:
 *   const compressed = await compressImage(file);
 *   formData.append('photo', compressed);
 */
export function compressImage(
  file: File,
  maxWidth = 1920,
  quality = 0.8
): Promise<File> {
  return new Promise((resolve, reject) => {
    // Skip if already small enough
    if (file.size <= 1024 * 1024) {
      resolve(file);
      return;
    }

    const img = new Image();
    const url = URL.createObjectURL(file);

    img.onload = () => {
      URL.revokeObjectURL(url);

      let { width, height } = img;
      if (width > maxWidth) {
        height = Math.round((height * maxWidth) / width);
        width = maxWidth;
      }

      const canvas = document.createElement('canvas');
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext('2d');
      if (!ctx) {
        resolve(file);
        return;
      }

      ctx.drawImage(img, 0, 0, width, height);
      canvas.toBlob(
        (blob) => {
          if (!blob) {
            resolve(file);
            return;
          }
          const compressed = new File(
            [blob],
            file.name.replace(/\.\w+$/, '.jpg'),
            {
              type: 'image/jpeg',
              lastModified: Date.now(),
            }
          );
          resolve(compressed);
        },
        'image/jpeg',
        quality
      );
    };

    img.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error('Failed to load image'));
    };

    img.src = url;
  });
}
