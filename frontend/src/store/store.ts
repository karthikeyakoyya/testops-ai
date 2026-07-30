import { configureStore } from "@reduxjs/toolkit";
import filtersReducer from "./slices/filtersSlice";
import queryHistoryReducer from "./slices/queryHistorySlice";
import authReducer from "./slices/authSlice";

export const store = configureStore({
  reducer: {
    filters: filtersReducer,
    queryHistory: queryHistoryReducer,
    auth: authReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
