export type TPrepSupport = {
  name: string;
  phone: string;
  question: string;
};

export type TPrepSheet = {
  writtenAt: string;
  situation: string[];
  script: string;
  supports: TPrepSupport[];
  todos: string[];
  checked?: string[];
};
