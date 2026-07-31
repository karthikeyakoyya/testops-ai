import queryHistoryReducer, { addQuery } from "@/store/slices/queryHistorySlice";

describe("queryHistorySlice", () => {
  it("adds a query entry to the front of the list", () => {
    const state = queryHistoryReducer(
      { entries: [] },
      addQuery({ query: "thermal failures", understood: true })
    );
    expect(state.entries).toHaveLength(1);
    expect(state.entries[0]?.query).toBe("thermal failures");
    expect(state.entries[0]?.understood).toBe(true);
  });

  it("keeps the most recent query first", () => {
    let state = queryHistoryReducer({ entries: [] }, addQuery({ query: "first", understood: true }));
    state = queryHistoryReducer(state, addQuery({ query: "second", understood: false }));

    expect(state.entries[0]?.query).toBe("second");
    expect(state.entries[1]?.query).toBe("first");
  });

  it("caps history at 20 entries", () => {
    let state = { entries: [] as { query: string; understood: boolean; timestamp: number }[] };
    for (let i = 0; i < 25; i++) {
      state = queryHistoryReducer(state, addQuery({ query: `query ${i}`, understood: true }));
    }
    expect(state.entries).toHaveLength(20);
    expect(state.entries[0]?.query).toBe("query 24"); // most recent kept
  });
});
