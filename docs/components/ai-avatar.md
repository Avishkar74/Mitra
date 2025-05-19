```mermaid
stateDiagram-v2
    [*] --> Neutral
    
    state "Emotion States" as ES {
        Neutral --> Positive : Good code patterns
        Neutral --> Concerned : Suboptimal patterns
        Neutral --> Confused : Poor patterns
        Neutral --> Focused : Active coding
        Neutral --> Surprised : Language change
        
        Positive --> Neutral : Idle timeout
        Concerned --> Neutral : Pattern fixed
        Confused --> Neutral : Code improved
        Focused --> Neutral : Coding pause
        Surprised --> Neutral : After delay
    }
    
    state "Eye Tracking" as ET {
        state "Mouse Following" as MF
        state "Code Focus" as CF
        state "User Focus" as UF
        
        MF --> CF : Code editing
        CF --> MF : Mouse movement
        MF --> UF : Voice interaction
        UF --> MF : Interaction end
    }
    
    state "Speaking States" as SS {
        state "Silent" as S
        state "Speaking" as SP
        
        S --> SP : Feedback trigger
        SP --> S : Message complete
    }

# AI Avatar Technical Documentation

## Overview
The AI Avatar system provides a dynamic, emotionally responsive interface using Rive animations and real-time state management.

## Technical Stack
- **Animation Engine**: Rive v7.2.0
- **State Management**: React Hooks + Context
- **Animation Format**: .riv (Vector Graphics)
- **Rendering**: React Rive
- **Event System**: Custom Event Bus

## Key Components

### 1. Emotion System
```typescript
type AvatarEmotion = 'neutral' | 'positive' | 'concerned' | 
                     'surprised' | 'confused' | 'focused';

interface EmotionState {
  current: AvatarEmotion;
  intensity: number;
  duration: number;
}

const emotionConfig = {
  positive: { minDuration: 2000, maxIntensity: 1.0 },
  concerned: { minDuration: 1500, maxIntensity: 0.8 },
  surprised: { minDuration: 1000, maxIntensity: 1.0 },
  confused: { minDuration: 2000, maxIntensity: 0.7 },
  focused: { minDuration: 3000, maxIntensity: 0.9 },
  neutral: { minDuration: 1000, maxIntensity: 0.5 }
};
```

### 2. Eye Tracking System
```typescript
interface EyePosition {
  x: number;
  y: number;
  focusPoint?: 'code' | 'user' | 'free';
}

const eyeTrackingConfig = {
  smoothing: 0.15,
  maxRange: { x: 10, y: 10 },
  focusPoints: {
    code: { x: 5, y: 5 },
    user: { x: 0, y: 0 }
  }
};
```

### 3. Speaking Animation
```typescript
interface SpeakingState {
  isSpeaking: boolean;
  message: string;
  duration: number;
  amplitude: number;
}
```

## Rive Animation States

### 1. Main State Machine
- Idle
- Speaking
- Blinking
- EmotionTransition
- EyeMovement

### 2. Inputs
- emotionType: number
- isSpeaking: boolean
- eyeX: number
- eyeY: number
- blinkRate: number

### 3. Outputs
- currentEmotion: string
- isAnimating: boolean

## Integration Points

### 1. Code Analysis Integration
```typescript
interface CodeAnalysisReaction {
  emotion: AvatarEmotion;
  message?: string;
  duration?: number;
}

const handleCodeAnalysis = (analysis: CodeAnalysisResult) => {
  if (analysis.patterns.includes('optimal')) {
    return { emotion: 'positive', duration: 2000 };
  }
  // ... other pattern reactions
};
```

### 2. Voice Interaction
```typescript
interface VoiceInteractionState {
  isListening: boolean;
  confidence: number;
  lastCommand?: string;
}
```

## Performance Optimizations

### 1. Animation Performance
- RAF (Request Animation Frame) for smooth animations
- GPU acceleration for rendering
- State batching for multiple updates

### 2. Resource Management
- Lazy loading of animation assets
- Memory cleanup for unused states
- Event listener garbage collection

## Timeline and Milestones

### Phase 1: Basic Avatar (Completed)
- ✅ Emotion states
- ✅ Basic animations
- ✅ Eye tracking
- ✅ Speaking states

### Phase 2: Enhanced Interactions (In Progress)
- 🔄 Advanced eye tracking (ETA: June 5, 2025)
- 🔄 Smoother transitions (ETA: June 20, 2025)
- 🔄 Performance optimizations (ETA: July 1, 2025)

### Phase 3: Advanced Features (Planned)
- ⏳ Voice synchronization (ETA: July 15, 2025)
- ⏳ Gesture recognition (ETA: August 1, 2025)
- ⏳ Personality adaptations (ETA: August 15, 2025)

## Testing Strategy
```typescript
describe('AIAvatar', () => {
  test('emotion transitions', () => {});
  test('eye tracking accuracy', () => {});
  test('speaking animations', () => {});
  test('performance metrics', () => {});
});
```

## Known Issues and Solutions
1. **Animation Jank**
   - Issue: Stuttering during complex transitions
   - Solution: Implemented animation buffering
   
2. **Memory Usage**
   - Issue: Growing memory usage
   - Solution: State cleanup and asset management
   
3. **Browser Support**
   - Issue: Safari animation inconsistencies
   - Solution: Vendor-specific optimizations

## Future Enhancements
1. **3D Avatar Option** (Q3 2025)
2. **Customizable Appearances** (Q3 2025)
3. **Motion Capture Integration** (Q4 2025)
4. **Multi-language Speech** (Q4 2025)
```
