import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { classesApi } from "../api/predictions";

export function useClasses() {
  const { data: classes = [], ...rest } = useQuery({
    queryKey: ["classes"],
    queryFn: classesApi.list,
    staleTime: Infinity,
  });
  const labelByName = useMemo(() => Object.fromEntries(classes.map((c) => [c.name, c.label_fr])), [classes]);
  return { classes, labelByName, ...rest };
}
