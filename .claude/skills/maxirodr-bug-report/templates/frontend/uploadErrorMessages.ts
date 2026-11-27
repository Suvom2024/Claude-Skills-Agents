/**
 * Maps file upload error codes to user-friendly messages.
 *
 * Works with react-dropzone error codes and common upload scenarios.
 *
 * Usage:
 *   import { getUploadErrorMessage } from './uploadErrorMessages';
 *
 *   onDropRejected={(rejections) => {
 *     const msg = getUploadErrorMessage(rejections[0].errors[0].code);
 *     toast.error(msg);
 *   }}
 */

const ERROR_MESSAGES: Record<string, string> = {
  'file-too-large': 'The file is too large. Please choose a smaller file.',
  'file-too-small': 'The file is too small.',
  'too-many-files': 'Too many files. Please select fewer files.',
  'file-invalid-type':
    'Invalid file type. Please check the accepted formats.',
};

/**
 * Get a user-friendly error message for a file upload error code.
 *
 * @param code - Error code from react-dropzone or custom upload logic
 * @param fallback - Optional custom fallback message
 * @returns User-friendly error message
 */
export function getUploadErrorMessage(
  code: string,
  fallback = 'Error uploading file. Please try again.'
): string {
  return ERROR_MESSAGES[code] || fallback;
}
