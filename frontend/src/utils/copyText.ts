export const copyText = async (text: string, field: HTMLTextAreaElement | null) => {
  if (navigator.clipboard) return navigator.clipboard.writeText(text);

  field?.select();
  if (!field || !document.execCommand('copy')) throw new Error('copy failed');
};
