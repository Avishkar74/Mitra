/**
 * Type definitions for webSpeechService
 */

export interface SpeechRecognitionOptions {
  lang?: string;
  continuous?: boolean;
  interimResults?: boolean;
  maxAlternatives?: number;
  onResult?: (result: RecognitionResult) => void;
  onError?: (error: any) => void;
  onEnd?: () => void;
  onStart?: () => void;
}

export interface RecognitionResult {
  transcript: string;
  confidence: number;
  isFinal: boolean;
}

export interface SpeechSynthesisOptions {
  text: string;
  lang?: string;
  voiceName?: string;
  rate?: number;
  pitch?: number;
  volume?: number;
}

export interface WebSpeechVoice {
  name: string;
  lang: string;
  voiceURI: string;
  localService: boolean;
  default: boolean;
}

declare const webSpeechService: {
  recognitionSupported: boolean;
  synthesisSupported: boolean;
  recognizing: boolean;
  voices: WebSpeechVoice[];
  loadVoices: () => WebSpeechVoice[];
  syncVoicesWithBackend: () => Promise<void>;
  startRecognition: (options?: SpeechRecognitionOptions) => boolean;
  stopRecognition: () => void;
  speak: (options: SpeechSynthesisOptions) => Promise<void>;
  cancel: () => void;
  syncRecognitionResult: (result: RecognitionResult) => Promise<any>;
  updateAvailableVoices: (voices: WebSpeechVoice[]) => Promise<void>;
};

export default webSpeechService;
