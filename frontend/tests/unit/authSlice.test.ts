import authReducer, { setUser, clearUser, type AuthUser } from "@/store/slices/authSlice";

const mockUser: AuthUser = {
  id: "abc-123",
  username: "karthik",
  email: "karthik@example.com",
  role: "engineer",
  first_name: "",
  last_name: "",
};

describe("authSlice", () => {
  it("returns the initial state", () => {
    const state = authReducer(undefined, { type: "@@INIT" });
    expect(state).toEqual({ user: null, status: "idle" });
  });

  it("setUser stores the user and marks status as authenticated", () => {
    const state = authReducer(undefined, setUser(mockUser));
    expect(state.user).toEqual(mockUser);
    expect(state.status).toBe("authenticated");
  });

  it("clearUser resets the user and marks status as unauthenticated", () => {
    const loggedIn = authReducer(undefined, setUser(mockUser));
    const loggedOut = authReducer(loggedIn, clearUser());
    expect(loggedOut.user).toBeNull();
    expect(loggedOut.status).toBe("unauthenticated");
  });
});
