import React from 'react';
import {
  UserProfile,
  LanguageSelector,
  ProgressSection,
  AIAvatarBox,
  PasteQuestionSection,
  SearchSection,
  SocialLinks,
} from '../components/features/dashboard';

// Placeholder imports for subcomponents (to be implemented or reused)
// import UserProfile from '../components/dashboard/UserProfile';
// import LanguageSelector from '../components/dashboard/LanguageSelector';
// import ProgressSection from '../components/dashboard/ProgressSection';
// import AIAvatarBox from '../components/dashboard/AIAvatarBox';
// import PasteQuestionSection from '../components/dashboard/PasteQuestionSection';
// import SearchSection from '../components/dashboard/SearchSection';
// import SocialLinks from '../components/dashboard/SocialLinks';

const DashboardPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 text-gray-900 dark:text-gray-100">
      <div className="max-w-7xl mx-auto py-10 px-4 grid grid-cols-12 gap-8">
        {/* Profile Card */}
        <div className="col-span-3 bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 flex flex-col gap-6">
          <UserProfile />
          <LanguageSelector />
          <SocialLinks />
        </div>
        {/* Stats and Avatar */}
        <div className="col-span-6 flex flex-col gap-8">
          <div className="flex gap-8">
            <div className="flex-1 bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 flex flex-col items-center justify-center">
              <ProgressSection />
            </div>
            <div className="flex-1 bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 flex items-center justify-center">
              <AIAvatarBox />
            </div>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
            <PasteQuestionSection />
          </div>
        </div>
        {/* Search and Questions */}
        <div className="col-span-3 flex flex-col gap-8">
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6">
            <SearchSection />
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage; 