import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { predictionsApi } from "../api/predictions";

export function useHistory({ page, validated }) {
  return useQuery({
    queryKey: ["predictions", { page, validated }],
    queryFn: () => predictionsApi.list({ page, pageSize: 10, validated }),
    placeholderData: keepPreviousData,
  });
}
