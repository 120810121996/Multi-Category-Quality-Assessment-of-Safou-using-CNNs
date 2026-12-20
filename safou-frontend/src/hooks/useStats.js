import { useQuery } from "@tanstack/react-query";
import { adminApi } from "../api/admin";

export function useStats(days) {
  return useQuery({ queryKey: ["stats", { days }], queryFn: () => adminApi.stats({ days }) });
}
