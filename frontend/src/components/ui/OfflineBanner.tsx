import React from "react";
import { WifiOff } from "lucide-react";
import { useOnlineStatus } from "../../hooks/useOnlineStatus";
import { useAuthStore } from "../../store/useAuthStore";

export const OfflineBanner: React.FC = () => {
  const isOnline = useOnlineStatus();
  const draftsCount = useAuthStore((s) => s.offlineDrafts.length);

  if (isOnline && draftsCount === 0) return null;

  return (
    <div
      role="status"
      className={`px-4 py-2 text-xs font-medium flex items-center justify-center gap-2 ${
        !isOnline ? "bg-amber-600 text-white" : "bg-blue-50 text-blue-900 border-b border-blue-200"
      }`}
    >
      {!isOnline && (
        <>
          <WifiOff className="w-4 h-4" />
          <span>You are offline. New issue reports will be saved locally as drafts until connectivity returns.</span>
        </>
      )}
      {isOnline && draftsCount > 0 && (
        <span>You have {draftsCount} offline report draft(s) ready to sync in Report Issue.</span>
      )}
    </div>
  );
};
