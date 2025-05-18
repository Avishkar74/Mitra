import React, { useState } from 'react';

/**
 * QuestionBrowser - Component for browsing and selecting questions
 * Allows filtering by difficulty and searching by keywords
 */
const QuestionBrowser: React.FC = () => {
  const [difficulty, setDifficulty] = useState<'all' | 'easy' | 'medium' | 'hard'>('all');
  const [searchQuery, setSearchQuery] = useState<string>('');
  
  // Mock questions data (will be replaced with API calls later)
  const mockQuestions = [
    { id: 1, title: 'Two Sum', difficulty: 'easy', category: 'arrays' },
    { id: 2, title: 'Valid Parentheses', difficulty: 'easy', category: 'stacks' },
    { id: 3, title: 'Best Time to Buy and Sell Stock', difficulty: 'medium', category: 'arrays' },
    { id: 4, title: 'Merge K Sorted Lists', difficulty: 'hard', category: 'linked-lists' },
  ];

  // Filter questions based on difficulty and search query
  const filteredQuestions = mockQuestions.filter(q => 
    (difficulty === 'all' || q.difficulty === difficulty) && 
    q.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="question-browser">
      <div className="search-bar">
        <input 
          type="text" 
          placeholder="Search questions..." 
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
      </div>
      
      <div className="difficulty-filters">
        <button 
          className={difficulty === 'all' ? 'active' : ''} 
          onClick={() => setDifficulty('all')}
        >
          All
        </button>
        <button 
          className={difficulty === 'easy' ? 'active' : ''} 
          onClick={() => setDifficulty('easy')}
        >
          Easy (5)
        </button>
        <button 
          className={difficulty === 'medium' ? 'active' : ''} 
          onClick={() => setDifficulty('medium')}
        >
          Medium (5)
        </button>
        <button 
          className={difficulty === 'hard' ? 'active' : ''} 
          onClick={() => setDifficulty('hard')}
        >
          Hard (5)
        </button>
      </div>
      
      <div className="question-list">
        {filteredQuestions.map(question => (
          <div key={question.id} className={`question-item ${question.difficulty}`}>
            <h3>{question.title}</h3>
            <span className="difficulty-badge">{question.difficulty}</span>
            <span className="category-badge">{question.category}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default QuestionBrowser;
