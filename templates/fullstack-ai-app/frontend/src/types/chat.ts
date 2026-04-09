export type ChatRequest = {
  prompt: string;
};

export type Citation = {
  source_id: string;
  title?: string;
  location?: string;
  score?: number;
};

export type ChatResponse = {
  answer: string;
  citations: Citation[];
};
