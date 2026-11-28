// RootLayout.tsx
import { Outlet } from "react-router-dom";

import { CHAT_ENABLED } from "../api/chat";
import { ChatWidget } from "../components/chat/ChatWidget";

export default function RootLayout() {

  return (
    <>
      <Outlet />
      {CHAT_ENABLED && <ChatWidget />}
    </>
  );
}
