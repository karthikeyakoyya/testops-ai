import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

interface QueryHistoryEntry {
  query: string;
  understood: boolean;
  timestamp: number;
}

interface QueryHistoryState {
  entries: QueryHistoryEntry[];
}

const initialState: QueryHistoryState = { entries: [] };

const queryHistorySlice = createSlice({
  name: "queryHistory",
  initialState,
  reducers: {
    addQuery(state, action: PayloadAction<{ query: string; understood: boolean }>) {
      state.entries.unshift({ ...action.payload, timestamp: Date.now() });
      state.entries = state.entries.slice(0, 20); // keep last 20
    },
  },
});

export const { addQuery } = queryHistorySlice.actions;
export default queryHistorySlice.reducer;
