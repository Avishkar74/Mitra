/**
 * Voice Command Service
 * This service processes speech recognition results and maps them to application commands
 */

// Define command types
export type CommandAction = 
  | 'RUN_CODE' 
  | 'SUBMIT_CODE' 
  | 'RESET_CODE'
  | 'CLEAR_CODE'
  | 'CHANGE_LANGUAGE_JAVASCRIPT'
  | 'CHANGE_LANGUAGE_PYTHON'
  | 'CHANGE_LANGUAGE_CPP'
  | 'INSERT_FOR_LOOP'
  | 'INSERT_WHILE_LOOP'
  | 'INSERT_IF'
  | 'INSERT_FUNCTION'
  | 'INSERT_CLASS'
  | 'INSERT_COMMENT'
  | 'INDENT_CODE'
  | 'OUTDENT_CODE'
  | 'FORMAT_CODE'
  | 'STOP_SPEAKING'
  | 'SPEAK_RESPONSE'
  | 'MUTE_VOICE'
  | 'UNMUTE_VOICE'
  | 'ASK_AI'
  | 'ASK_AI_HELP';

export type CommandCategory = 'navigation' | 'editor' | 'ai' | 'voice' | 'system';

export interface CommandResult {
  command: string;
  action: CommandAction | string;
  category: CommandCategory;
  parameters?: string;
}

export interface QueryResult {
  text: string;
  isQuestion: boolean;
  type: 'query';
  originalText: string;
  technicalTermsCorrected: boolean;
}

export interface CommandMatchResult extends CommandResult {
  exact: boolean;
}

// List of available voice commands grouped by category
const VOICE_COMMANDS: Record<CommandCategory, Record<string, string>> = {
  voice: {
    // Voice-specific commands are handled by voice recognition system directly
  },
  navigation: {
    'go to dashboard': '/dashboard',
    'go to home': '/',
    'open dashboard': '/',
    'go to solve': '/solve',
    'open solve': '/solve',
    'solve problem': '/solve',
    'go to speech demo': '/speech',
    'open speech demo': '/speech',
  },
  editor: {
    'run code': 'RUN_CODE',
    'submit code': 'SUBMIT_CODE',
    'reset code': 'RESET_CODE',
    'clear code': 'CLEAR_CODE',
    'change to javascript': 'CHANGE_LANGUAGE_JAVASCRIPT',
    'change to python': 'CHANGE_LANGUAGE_PYTHON',
    'change to c plus plus': 'CHANGE_LANGUAGE_CPP',
    'change language to javascript': 'CHANGE_LANGUAGE_JAVASCRIPT',
    'change language to python': 'CHANGE_LANGUAGE_PYTHON',
    'change language to c plus plus': 'CHANGE_LANGUAGE_CPP',
    'add for loop': 'INSERT_FOR_LOOP',
    'add while loop': 'INSERT_WHILE_LOOP',
    'add if statement': 'INSERT_IF',
    'add function': 'INSERT_FUNCTION',
    'add class': 'INSERT_CLASS',
    'add comment': 'INSERT_COMMENT',
    'indent code': 'INDENT_CODE',
    'outdent code': 'OUTDENT_CODE',
    'format code': 'FORMAT_CODE',
  },
  ai: {
    'ask mitra': 'ASK_AI',
    'help me': 'ASK_AI_HELP',
    'explain this': 'ASK_AI_EXPLAIN',
    'fix my code': 'ASK_AI_FIX',
    'optimize my code': 'ASK_AI_OPTIMIZE',
    'explain code': 'EXPLAIN_CODE',
    'find bugs': 'FIND_BUGS',
    'suggest improvements': 'SUGGEST_IMPROVEMENTS',
    'generate test cases': 'GENERATE_TESTS',
    'explain time complexity': 'EXPLAIN_COMPLEXITY',
    'show solution': 'SHOW_SOLUTION',
  },
  system: {
    'stop listening': 'STOP_LISTENING',
    'start listening': 'START_LISTENING',
    'stop speaking': 'STOP_SPEAKING',
    'speak response': 'SPEAK_RESPONSE',
    'mute voice': 'MUTE_VOICE',
    'unmute voice': 'UNMUTE_VOICE',
    'increase volume': 'INCREASE_VOLUME',
    'decrease volume': 'DECREASE_VOLUME',
    'speak faster': 'INCREASE_RATE',
    'speak slower': 'DECREASE_RATE',
  }
};

// Technical programming terms that might need correction
const TECHNICAL_TERMS = {
  'four loop': 'for loop',
  'while true loop': 'while true',
  'eye equals': 'i =',
  'jay equals': 'j =',
  'eye plus plus': 'i++',
  'eye minus minus': 'i--',
  'eye plus equals': 'i +=',
  'eye minus equals': 'i -=',
  'equals equals': '==',
  'triple equals': '===',
  'not equals': '!=',
  'arrow function': '=>',
  'async await': 'async/await',
  'try catch': 'try/catch',
  'if else': 'if/else',
  'length minus one': 'length - 1',
  'length plus one': 'length + 1',
  'push to array': 'push',
  'pop from array': 'pop',
  'console log': 'console.log',
  'return null': 'return null',
  'return true': 'return true',
  'return false': 'return false',
};

/**
 * Process speech transcript to identify commands
 * @param transcript The speech recognition transcript
 * @returns Object containing the matched command and category, or null if no match
 */
export function processSpeechCommand(transcript: string): CommandResult | null {
  if (!transcript) return null;
  
  // Normalize transcript (lowercase, remove punctuation, and extra spaces)
  const normalizedTranscript = transcript
    .toLowerCase()
    .replace(/[.,?!;:]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  
  // First, correct any technical terms
  let processedTranscript = normalizedTranscript;
  for (const [spoken, technical] of Object.entries(TECHNICAL_TERMS)) {
    const regex = new RegExp(`\\b${spoken}\\b`, 'gi');
    processedTranscript = processedTranscript.replace(regex, technical);
  }
  
  // Try to match a command
  for (const [category, commands] of Object.entries(VOICE_COMMANDS)) {
    for (const [commandPhrase, action] of Object.entries(commands)) {
      // Look for the exact command
      if (processedTranscript === commandPhrase) {
        return {
          category: category as CommandCategory,
          command: commandPhrase,
          action: action as CommandAction,
          parameters: undefined
        };
      }
      
      // Also look for commands within the transcript
      if (processedTranscript.includes(commandPhrase)) {
        // Extract any parameters after the command
        const params = processedTranscript
          .substring(processedTranscript.indexOf(commandPhrase) + commandPhrase.length)
          .trim();
          
        return {
          category: category as CommandCategory,
          command: commandPhrase,
          action: action as CommandAction,
          parameters: params || undefined
        };
      }
    }
  }
  
  return null;
}

/**
 * Process AI queries from speech
 * This extracts questions that should be sent to the AI
 * @param transcript The speech recognition transcript
 * @returns The processed query or null if not a query
 */
export function processSpeechQuery(transcript: string): QueryResult | null {
  if (!transcript) return null;
  
  // Normalize the transcript
  const normalizedTranscript = transcript.toLowerCase();
  
  // First, correct any technical terms
  let processedTranscript = transcript;
  for (const [spoken, technical] of Object.entries(TECHNICAL_TERMS)) {
    const regex = new RegExp(`\\b${spoken}\\b`, 'gi');
    processedTranscript = processedTranscript.replace(regex, technical);
  }
  
  // Check for common question patterns
  const isQuestion = 
    normalizedTranscript.startsWith("what") ||
    normalizedTranscript.startsWith("how") ||
    normalizedTranscript.startsWith("why") ||
    normalizedTranscript.startsWith("when") ||
    normalizedTranscript.startsWith("where") ||
    normalizedTranscript.startsWith("which") ||
    normalizedTranscript.startsWith("can you") ||
    normalizedTranscript.startsWith("could you") ||
    normalizedTranscript.startsWith("tell me") ||
    // Add programming-specific question starters
    normalizedTranscript.includes("explain") ||
    normalizedTranscript.includes("help me with") ||
    normalizedTranscript.includes("how to") ||
    normalizedTranscript.includes("what's wrong with") ||
    normalizedTranscript.includes("fix this") ||
    normalizedTranscript.includes("debug this") ||
    normalizedTranscript.includes("optimize this");
    if (isQuestion) {
    return {
      type: 'query',
      text: processedTranscript,
      originalText: transcript,
      technicalTermsCorrected: processedTranscript !== transcript,
      isQuestion: true
    };
  }
  
  return null;
}

const voiceCommandService = {
  processSpeechCommand,
  processSpeechQuery,
  VOICE_COMMANDS,
  TECHNICAL_TERMS
};

export default voiceCommandService;
