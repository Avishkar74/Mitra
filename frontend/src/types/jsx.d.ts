// This file provides type declarations for JSX/TSX components
declare module "*.jsx" {
  import React from "react";
  const Component: React.ComponentType<any>;
  export default Component;
}
