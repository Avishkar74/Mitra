import React, { useState, useEffect, useCallback } from 'react';
import RiveAvatar from './RiveAvatar';
import type { AvatarEmotion, EyePosition } from '../../types/avatar';
import type { CodingQuestion } from '../../types/questions';

/**
 * Props for the AIAvatar component
 * @typedef {Object} AIAvatarProps
 * @property {CodingQuestion | null} [selectedQuestion] - The currently selected coding question
 * @property {string} [currentCode] - The current code in the editor
 * @property {string} [currentLanguage] - The programming language of the current code
 */
interface AIAvatarProps {
  selectedQuestion?: CodingQuestion | null;
  currentCode?: string;
  currentLanguage?: string;
}

/**
 * An AI Avatar component that displays different emotions based on user interaction
 * and shows feedback messages to the user.
 */
const AIAvatar: React.FC<AIAvatarProps> = ({
  currentCode,
  selectedQuestion,
  currentLanguage = 'javascript'
}) => {
  // State for avatar's emotion and speech
  const [emotion, setEmotion] = useState<AvatarEmotion>('neutral');
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [eyePosition, setEyePosition] = useState<EyePosition>({ x: 0, y: 0 });

  // Update emotion based on question difficulty and current language
  useEffect(() => {
    if (selectedQuestion) {
      if (selectedQuestion.difficulty === 'hard') {
        setEmotion('focused');
      } else if (selectedQuestion.difficulty === 'medium') {
        setEmotion('concerned');
      } else {
        setEmotion('positive');
      }
    }
  }, [selectedQuestion]);

  // Change emotion when language changes
  useEffect(() => {
    setIsSpeaking(true);
    setEmotion('surprised');
    const timer = setTimeout(() => {
      setIsSpeaking(false);
      setEmotion('neutral');
    }, 2000);
    return () => clearTimeout(timer);
  }, [currentLanguage]);

  // Track mouse movement to move eyes
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      // Calculate relative position from the center of the screen
      const centerX = window.innerWidth / 2;
      const centerY = window.innerHeight / 2;
      
      // Calculate normalized vector from center to mouse (-1 to 1 range)
      const x = (e.clientX - centerX) / (window.innerWidth / 2);
      const y = (e.clientY - centerY) / (window.innerHeight / 2);
      
      // Scale the movement (adjust these values to control eye movement range)
      setEyePosition({
        x: x * 10,  // Scale to -10 to 10 range
        y: y * 10
      });
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  // Track code changes to adjust avatar focus
  useEffect(() => {
    if (currentCode && currentCode.trim().length > 0) {
      // When coding, focus eyes on the editor
      setEyePosition({ x: 5, y: 5 });
      setEmotion('focused');
    } else {
      setEmotion('neutral');
    }
  }, [currentCode]);

  // Simulate speaking when analyzing code
  useEffect(() => {
    if (currentCode && currentCode.trim().length > 0) {
      setIsSpeaking(true);
      const timer = setTimeout(() => setIsSpeaking(false), 2000);
      return () => clearTimeout(timer);
    }
  }, [currentCode]);

  // Update emotion based on code context
  const updateEmotionBasedOnCode = useCallback((code: string) => {
    if (!code.trim()) {
      setEmotion('neutral');
      return;
    }

    // Look for syntax issues
    if (code.includes('error') || code.includes('undefined') || code.includes('null')) {
      setEmotion('concerned');
      return;
    }

    // Look for good practices
    if (code.includes('function') || code.includes('return') || code.includes('const')) {
      setEmotion('positive');
      return;
    }

    // Default to focused when coding
    setEmotion('focused');
  }, []);

  useEffect(() => {
    if (currentCode) {
      updateEmotionBasedOnCode(currentCode);
    }
  }, [currentCode, updateEmotionBasedOnCode]);

  // Smart code analysis for Two Sum problem
  const analyzeTwoSumSolution = useCallback((code: string) => {
    // Check for optimal solution patterns
    const hasHashMap = code.includes('Map') || code.includes('dict') || 
                      code.includes('unordered_map') || code.includes('{}');
    const hasComplement = code.includes('complement') || 
                         code.includes('target - ') || 
                         code.includes('target-');
    const hasProperLoop = code.includes('for') || code.includes('while');
    const hasReturn = code.includes('return [') || code.includes('return {');
    
    if (hasHashMap && hasComplement && hasProperLoop && hasReturn) {
      setEmotion('positive');
      setIsSpeaking(true);
      setTimeout(() => setIsSpeaking(false), 2000);
    } else if (code.includes('for') && code.match(/for.*for/s)) {
      // Detected nested loops - not optimal O(n²) solution
      setEmotion('confused');
      setIsSpeaking(true);
    } else if (hasHashMap || hasComplement) {
      // On the right track, but not complete
      setEmotion('concerned');
    } else if (code.trim().length > 10) {
      // Some code written, but not showing optimal patterns
      setEmotion('focused');
    } else {
      setEmotion('neutral');
    }
  }, []);

  // Analyze code changes
  useEffect(() => {
    if (currentCode) {
      analyzeTwoSumSolution(currentCode);
    }
  }, [currentCode, analyzeTwoSumSolution]);

  return (
    <div className="w-full h-full">
      <RiveAvatar 
        emotion={emotion}
        isSpeaking={isSpeaking}
        eyePosition={eyePosition}
      />
    </div>
  );
};

export default AIAvatar;
