"use client";

import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { yupResolver } from "@hookform/resolvers/yup";
import * as yup from "yup";
import { useUpdateUser, useOrganizations } from "../../hooks/api";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import { Card, CardContent, CardHeader } from "../ui/Card";
import { LoadingSpinner } from "../LoadingSpinner";
import { UserAccountResponse } from "../../types/api";

const schema = yup.object({
  email: yup.string().email("Invalid email").required("Email is required"),
  first_name: yup.string().required("First name is required"),
  last_name: yup.string().required("Last name is required"),
  status: yup
    .string()
    .oneOf(["active", "inactive"], "Invalid status")
    .required("Status is required"),
  role_names: yup.array().of(yup.string()).optional(),
});

type FormData = yup.InferType<typeof schema>;

interface UpdateUserFormProps {
  user: UserAccountResponse;
  onSuccess?: () => void;
  onCancel?: () => void;
}

export default function UpdateUserForm({
  user,
  onSuccess,
  onCancel,
}: UpdateUserFormProps) {
  const [selectedRoles, setSelectedRoles] = useState<string[]>([]);
  const { data: organizations, isLoading: orgsLoading } = useOrganizations();
  const updateUserMutation = useUpdateUser();

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    reset,
  } = useForm<FormData>({
    resolver: yupResolver(schema) as any,
  });

  const availableRoles = [
    { id: "admin", name: "Admin" },
    { id: "super_admin", name: "Super Admin" },
    { id: "vecny_gestor", name: "Vecny Gestor" },
    { id: "commission", name: "Commission" },
    { id: "uchadzac", name: "Uchadzac" },
  ];

  useEffect(() => {
    if (user) {
      const roleNames =
        user.roles
          ?.map((role) => {
            if (role.name) return role.name;
            return undefined;
          })
          .filter((role): role is string => role !== undefined) || [];

      reset({
        email: user.email,
        first_name: user.person?.first_name || "",
        last_name: user.person?.last_name || "",
        status: user.status as "active" | "inactive",
        role_names: roleNames,
      });
      setSelectedRoles(roleNames);
    }
  }, [user, reset]);

  const handleRoleToggle = (roleId: string) => {
    const newRoles = selectedRoles.includes(roleId)
      ? selectedRoles.filter((id) => id !== roleId)
      : [...selectedRoles, roleId];

    setSelectedRoles(newRoles);
    setValue("role_names", newRoles);
  };

  const onSubmit = async (data: any) => {
    try {
      await updateUserMutation.mutateAsync({
        userId: user.id,
        data: {
          email: data.email,
          first_name: data.first_name,
          last_name: data.last_name,
          status: data.status,
          role_names:
            data.role_names?.filter(
              (role: any): role is string => role !== undefined,
            ) || [],
        },
      });
      onSuccess?.();
    } catch (error) {
      console.error("Failed to update user:", error);
    }
  };

  if (orgsLoading) {
    return <LoadingSpinner />;
  }

  return (
    <Card className="w-full max-w-2xl mx-auto">
      <CardHeader>
        <h2 className="text-xl font-semibold">Upraviť používateľa</h2>
        <p className="text-gray-600">Upravte informácie o používateľovi</p>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Email *
              </label>
              <Input
                {...register("email")}
                type="email"
                placeholder="používateľ@example.com"
                error={errors.email?.message}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Status *
              </label>
              <select
                {...register("status")}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="active">Aktívny</option>
                <option value="inactive">Neaktívny</option>
              </select>
              {errors.status && (
                <p className="text-red-500 text-sm mt-1">
                  {errors.status.message}
                </p>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Meno *
              </label>
              <Input
                {...register("first_name")}
                placeholder="Ján"
                error={errors.first_name?.message}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Priezvisko *
              </label>
              <Input
                {...register("last_name")}
                placeholder="Novák"
                error={errors.last_name?.message}
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Roly *
            </label>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
              {availableRoles.map((role) => (
                <label key={role.id} className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    checked={selectedRoles.includes(role.id)}
                    onChange={() => handleRoleToggle(role.id)}
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-sm text-gray-700">{role.name}</span>
                </label>
              ))}
            </div>
            {errors.role_names && (
              <p className="text-red-500 text-sm mt-1">
                {errors.role_names.message}
              </p>
            )}
          </div>

          <div className="flex justify-end space-x-3 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={onCancel}
              disabled={updateUserMutation.isPending}
            >
              Zrušiť
            </Button>
            <Button type="submit" disabled={updateUserMutation.isPending}>
              {updateUserMutation.isPending ? "Ukladám..." : "Uložiť zmeny"}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
