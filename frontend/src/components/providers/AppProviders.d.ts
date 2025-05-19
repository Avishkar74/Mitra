import { FC, ReactNode } from 'react';

interface AppProvidersProps {
  children: ReactNode;
}

declare const AppProviders: FC<AppProvidersProps>;

export default AppProviders;
