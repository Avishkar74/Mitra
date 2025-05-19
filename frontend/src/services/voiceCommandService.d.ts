/**
 * Type definitions for voiceCommandService
 */

export interface VoiceCommandResult {
  category: string;
  command: string;
  action: string;
  exact: boolean;
  parameters?: string;
}

export interface VoiceQueryResult {
  type: 'query';
  text: string;
}

declare function processSpeechCommand(transcript: string): VoiceCommandResult | null;
declare function processSpeechQuery(transcript: string): VoiceQueryResult | null;

declare const voiceCommandService: {
  processSpeechCommand: typeof processSpeechCommand;
  processSpeechQuery: typeof processSpeechQuery;
  VOICE_COMMANDS: Record<string, Record<string, string>>;
};

export default voiceCommandService;
