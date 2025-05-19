import React from 'react';

// Placeholder imports for subcomponents (to be implemented or reused)
// import QuestionPanel from '../components/coding/QuestionPanel';
// import CodeEditorPanel from '../components/coding/CodeEditorPanel';
// import AIResponsePanel from '../components/coding/AIResponsePanel';

const CodingPage: React.FC = () => {
  return (
    <div className="coding-page-container flex flex-row min-h-screen">
      {/* Question Panel */}
      <aside className="w-1/3 p-4 bg-gray-50 border-r">
        {/* <QuestionPanel /> */}QuestionPanel
      </aside>
      {/* Main Coding Area */}
      <main className="flex-1 p-8 flex flex-col gap-6">
        {/* Code Editor Panel */}
        <div className="mb-6">{/* <CodeEditorPanel /> */}CodeEditorPanel</div>
        {/* AI Response Panel */}
        <div>{/* <AIResponsePanel /> */}AIResponsePanel</div>
      </main>
    </div>
  );
};

export default CodingPage; 