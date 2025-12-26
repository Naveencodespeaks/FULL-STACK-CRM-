import { create } from 'zustand'

export const useAssetsStore = create((set) => ({
  assets: [],
  setAssets: (assets: any[]) => set({ assets }),
}))