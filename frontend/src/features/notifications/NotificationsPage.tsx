import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { notificationsApi } from "../../services/api";
import { Card } from "../../components/ui/Card";

export const NotificationsPage: React.FC = () => {
  const qc = useQueryClient();
  const { data: items = [] } = useQuery({
    queryKey: ["notifications"],
    queryFn: notificationsApi.list,
  });

  const readMut = useMutation({
    mutationFn: (id: string) => notificationsApi.markRead(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notifications"] }),
  });

  return (
    <div className="max-w-2xl mx-auto space-y-4">
      <h1 className="text-2xl font-bold text-slate-900">Notifications</h1>
      {items.length === 0 ? (
        <p className="text-sm text-slate-500">No notifications yet.</p>
      ) : (
        items.map((n: any) => (
          <Card key={n.id} className={`p-4 flex items-center justify-between gap-3 ${!n.is_read ? "border-civic-600" : ""}`}>
            <div className="text-xs space-y-1">
              <p className="font-bold text-slate-900">{n.type.replace(/_/g, " ").toUpperCase()}</p>
              <p className="text-slate-600">{JSON.stringify(n.payload)}</p>
            </div>
            {!n.is_read && (
              <button
                onClick={() => readMut.mutate(n.id)}
                className="px-3 py-1 rounded bg-civic-700 text-white text-xs font-semibold shrink-0"
              >
                Mark Read
              </button>
            )}
          </Card>
        ))
      )}
    </div>
  );
};
