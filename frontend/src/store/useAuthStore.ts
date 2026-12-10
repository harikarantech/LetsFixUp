import { create } from "zustand";
import { persist } from "zustand/middleware";
import { OfflineDraft, User, UserRole } from "../types";

interface AuthState {
  accessToken: string | null;
  refreshToken: string | null;
  user: User | null;
  offlineDrafts: OfflineDraft[];
  setSession: (accessToken: string, refreshToken: string, user: User) => void;
  clearSession: () => void;
  hasRole: (...roles: UserRole[]) => boolean;
  addOfflineDraft: (draft: OfflineDraft) => void;
  removeOfflineDraft: (id: string) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      offlineDrafts: [],
      setSession: (accessToken, refreshToken, user) =>
        set({ accessToken, refreshToken, user }),
      clearSession: () =>
        set({ accessToken: null, refreshToken: null, user: null }),
      hasRole: (...roles) => {
        const u = get().user;
        if (!u) return false;
        const userRoles = u.memberships?.map((m) => m.role) ?? ["citizen"];
        return roles.some((r) => userRoles.includes(r));
      },
      addOfflineDraft: (draft) =>
        set((state) => ({ offlineDrafts: [draft, ...state.offlineDrafts] })),
      removeOfflineDraft: (id) =>
        set((state) => ({
          offlineDrafts: state.offlineDrafts.filter((d) => d.id !== id),
        })),
    }),
    {
      name: "letsfixup-storage",
    }
  )
);
