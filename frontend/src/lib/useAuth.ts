"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useDispatch, useSelector } from "react-redux";
import { getAccessToken } from "./auth";
import { apiFetch } from "./api";
import { setUser, clearUser, type AuthUser } from "@/store/slices/authSlice";
import type { RootState } from "@/store/store";

/**
 * Fetches the current user's profile on mount if a token exists, and redirects to
 * /login if there's no valid session. Used at the top of every protected page
 * (dashboard, query, run detail) rather than a Next.js middleware, since the auth
 * state depends on a client-only token in localStorage.
 */
export function useRequireAuth() {
  const dispatch = useDispatch();
  const router = useRouter();
  const status = useSelector((s: RootState) => s.auth.status);
  const [checked, setChecked] = useState(false);

  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      dispatch(clearUser());
      router.push("/login");
      return;
    }
    apiFetch<AuthUser>("/accounts/me/")
      .then((user) => {
        dispatch(setUser(user));
        setChecked(true);
      })
      .catch(() => {
        dispatch(clearUser());
        router.push("/login");
      });
  }, [dispatch, router]);

  return { checked, status };
}
