import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

interface FiltersState {
  statusFilter: string | null;
  categoryFilter: string | null;
  searchQuery: string;
}

const initialState: FiltersState = {
  statusFilter: null,
  categoryFilter: null,
  searchQuery: "",
};

const filtersSlice = createSlice({
  name: "filters",
  initialState,
  reducers: {
    setStatusFilter(state, action: PayloadAction<string | null>) {
      state.statusFilter = action.payload;
    },
    setCategoryFilter(state, action: PayloadAction<string | null>) {
      state.categoryFilter = action.payload;
    },
    setSearchQuery(state, action: PayloadAction<string>) {
      state.searchQuery = action.payload;
    },
    clearFilters(state) {
      state.statusFilter = null;
      state.categoryFilter = null;
      state.searchQuery = "";
    },
  },
});

export const { setStatusFilter, setCategoryFilter, setSearchQuery, clearFilters } =
  filtersSlice.actions;
export default filtersSlice.reducer;
