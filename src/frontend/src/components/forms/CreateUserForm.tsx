"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { yupResolver } from "@hookform/resolvers/yup";
import * as yup from "yup";
import { useCreateUser, useOrganizations } from "../../hooks/api";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import { Card, CardContent, CardHeader } from "../ui/Card";
import { LoadingSpinner } from "../LoadingSpinner";

const schema = yup.object({
  email: yup.string().email("Invalid email").required("Email is required"),
  first_name: yup.string().required("First name is required"),
  last_name: yup.string().required("Last name is required"),
  password: yup
    .string()
    .min(6, "Password must be at least 6 characters")
    .required("Password is required"),
  organization_id: yup.string().required("Organization is required"),
  role_names: yup
    .array()
    .of(yup.string())
    .min(1, "At least one role is required"),
});

type FormData = yup.InferType<typeof schema>;

interface CreateUserFormProps {
  onSuccess?: () => void;
  onCancel?: () => void;
}

export default function CreateUserForm({
  onSuccess,
  onCancel,
}: CreateUserFormProps) {
  const [selectedRoles, setSelectedRoles] = useState<string[]>([]);
  const { data: organizations, isLoading: orgsLoading } = useOrganizations();
  const createUserMutation = useCreateUser();

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    watch,
  } = useForm<FormData>({
    resolver: yupResolver(schema),
  });

  const selectedOrgId = watch("organization_id");

  const availableRoles = [
    { id: "admin", name: "Admin" },
    { id: "super_admin", name: "Super Admin" },
    { id: "vecny_gestor", name: "Vecny Gestor" },
    { id: "commission", name: "Commission" },
    { id: "uchadzac", name: "Uchadzac" },
  ];

  const handleRoleToggle = (roleId: string) => {
    const newRoles = selectedRoles.includes(roleId)
      ? selectedRoles.filter((id) => id !== roleId)
      : [...selectedRoles, roleId];

    setSelectedRoles(newRoles);
    setValue("role_names", newRoles);
  };

  const onSubmit = async (data: FormData) => {
    try {
      await createUserMutation.mutateAsync({
        ...data,
        role_names: selectedRoles,
      });
      onSuccess?.();
    } catch (error) {
      console.error("Failed to create user:", error);
    }
  };

  if (orgsLoading) {
    return <LoadingSpinner />;
  }

  return (
    <Card>
      <CardHeader>
        <h2 className="text-xl font-semibold">Create New User</h2>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                First Name *
              </label>
              <Input
                {...register("first_name")}
                placeholder="Enter first name"
                error={errors.first_name?.message}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Last Name *
              </label>
              <Input
                {...register("last_name")}
                placeholder="Enter last name"
                error={errors.last_name?.message}
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email *
            </label>
            <Input
              type="email"
              {...register("email")}
              placeholder="Enter email address"
              error={errors.email?.message}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Password *
            </label>
            <Input
              type="password"
              {...register("password")}
              placeholder="Enter password"
              error={errors.password?.message}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Organization *
            </label>
            <select
              {...register("organization_id")}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">Select organization</option>
              {organizations?.map((org) => (
                <option key={org.id} value={org.id}>
                  {org.name}
                </option>
              ))}
            </select>
            {errors.organization_id && (
              <p className="text-red-600 text-sm mt-1">
                {errors.organization_id.message}
              </p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Roles *
            </label>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
              {availableRoles.map((role) => (
                <label
                  key={role.id}
                  className="flex items-center space-x-2 cursor-pointer"
                >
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
              <p className="text-red-600 text-sm mt-1">
                {errors.role_names.message}
              </p>
            )}
          </div>

          <div className="flex justify-end space-x-3 pt-4">
            <Button type="button" variant="outline" onClick={onCancel}>
              Cancel
            </Button>
            <Button type="submit" disabled={createUserMutation.isPending}>
              {createUserMutation.isPending ? "Creating..." : "Create User"}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
