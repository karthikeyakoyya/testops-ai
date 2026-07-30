import filtersReducer, {
  setStatusFilter,
  setCategoryFilter,
  setSearchQuery,
  clearFilters,
} from "@/store/slices/filtersSlice";

describe("filtersSlice", () => {
  const initialState = { statusFilter: null, categoryFilter: null, searchQuery: "" };

  it("returns the initial state", () => {
    expect(filtersReducer(undefined, { type: "@@INIT" })).toEqual(initialState);
  });

  it("setStatusFilter updates only the status filter", () => {
    const state = filtersReducer(initialState, setStatusFilter("failed"));
    expect(state.statusFilter).toBe("failed");
    expect(state.categoryFilter).toBeNull();
  });

  it("clearFilters resets all filters even after multiple updates", () => {
    let state = filtersReducer(initialState, setStatusFilter("failed"));
    state = filtersReducer(state, setCategoryFilter("thermal"));
    state = filtersReducer(state, setSearchQuery("rf module"));

    const cleared = filtersReducer(state, clearFilters());
    expect(cleared).toEqual(initialState);
  });
});
