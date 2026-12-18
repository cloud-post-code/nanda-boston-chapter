import '@tanstack/react-query'

declare module '@tanstack/react-query' {
  interface Register {
    mutationMeta: {
      /** The caller shows the error itself; skip the global toast. */
      silent?: boolean
    }
  }
}
