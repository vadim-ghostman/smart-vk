import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../lib/api";
import { UserAccountResponse } from "../../types/api";

export const useUsersWithRoles = () => {
  return useQuery({
    queryKey: ["users-with-roles"],
    queryFn: async (): Promise<UserAccountResponse[]> => {
      const users = await apiClient.get<UserAccountResponse[]>("/users");

      const usersWithRoles = await Promise.all(
        users.map(async (user) => {
          try {
            const userWithRoles = await apiClient.get<UserAccountResponse>(
              `/users/${user.id}`,
            );
            return userWithRoles;
          } catch (error) {
            console.warn(`Failed to fetch roles for user ${user.id}:`, error);
            return user;
          }
        }),
      );

      return usersWithRoles;
    },
  });
};
