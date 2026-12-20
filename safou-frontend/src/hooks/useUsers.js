import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { adminApi } from "../api/admin";

export function useUsers() {
  const queryClient = useQueryClient();
  const refresh = () => queryClient.invalidateQueries({ queryKey: ["users"] });

  const users = useQuery({ queryKey: ["users"], queryFn: adminApi.listUsers });
  const createUser = useMutation({ mutationFn: adminApi.createUser, onSuccess: refresh });
  const updateUser = useMutation({
    mutationFn: ({ id, ...payload }) => adminApi.updateUser(id, payload),
    onSuccess: refresh,
  });
  return { users, createUser, updateUser };
}
