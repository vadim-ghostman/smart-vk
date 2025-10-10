"use client";

import React, { useState } from "react";
import { Users, Plus, Search, Filter, Edit, Trash2 } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";
import { Input } from "../../../components/ui/Input";
import { Badge } from "../../../components/ui/Badge";
import { useUsers, useDeleteUser } from "../../../hooks/api";
import { LoadingSpinner } from "../../../components/LoadingSpinner";
import { UserAccountResponse } from "../../../types/api";
import CreateUserForm from "../../../components/forms/CreateUserForm";
import UpdateUserForm from "../../../components/forms/UpdateUserForm";

export default function UserManagementPage() {
  const { data: users, isLoading, error } = useUsers();
  const deleteUserMutation = useDeleteUser();
  const [searchTerm, setSearchTerm] = useState("");
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [editingUser, setEditingUser] = useState<UserAccountResponse | null>(
    null,
  );

  const filteredUsers =
    users?.filter(
      (user) =>
        user?.person?.first_name
          ?.toLowerCase()
          .includes(searchTerm.toLowerCase()) ||
        user?.person?.last_name
          ?.toLowerCase()
          .includes(searchTerm.toLowerCase()) ||
        user?.email?.toLowerCase().includes(searchTerm.toLowerCase()),
    ) || [];

  const handleDeleteUser = async (userId: string) => {
    if (confirm("Are you sure you want to delete this user?")) {
      try {
        await deleteUserMutation.mutateAsync(userId);
      } catch (error) {
        console.error("Failed to delete user:", error);
      }
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Správa používateľov
            </h1>
            <p className="text-gray-600">
              Spravujte používateľov a ich oprávnenia
            </p>
          </div>
        </div>
        <LoadingSpinner />
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Správa používateľov
            </h1>
            <p className="text-gray-600">
              Spravujte používateľov a ich oprávnenia
            </p>
          </div>
        </div>
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <h3 className="text-red-800 font-medium">Error loading users</h3>
          <p className="text-red-600 text-sm mt-1">
            {error.message || "Failed to load users data"}
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Správa používateľov
          </h1>
          <p className="text-gray-600">
            Spravujte používateľov a ich oprávnenia
          </p>
        </div>
        <Button
          leftIcon={<Plus className="w-4 h-4" />}
          onClick={() => setShowCreateForm(true)}
        >
          Pridať používateľa
        </Button>
      </div>

      {showCreateForm && (
        <CreateUserForm
          onSuccess={() => {
            setShowCreateForm(false);
          }}
          onCancel={() => setShowCreateForm(false)}
        />
      )}

      {editingUser && (
        <UpdateUserForm
          user={editingUser}
          onSuccess={() => {
            setEditingUser(null);
          }}
          onCancel={() => setEditingUser(null)}
        />
      )}

      <Card>
        <CardHeader>
          <div className="flex items-center space-x-4">
            <div className="flex-1">
              <Input
                placeholder="Hľadať používateľov..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                leftIcon={<Search className="w-4 h-4" />}
              />
            </div>
            <Button variant="outline" leftIcon={<Filter className="w-4 h-4" />}>
              Filtrovať
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {filteredUsers.map((user) => (
              <div
                key={user.id}
                className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50"
              >
                <div className="flex items-center space-x-4">
                  <div className="w-10 h-10 bg-gray-200 rounded-full flex items-center justify-center">
                    <Users className="w-5 h-5 text-gray-600" />
                  </div>
                  <div>
                    <h3 className="font-medium text-gray-900">
                      {user?.person?.first_name || "Unknown"}{" "}
                      {user?.person?.last_name || "User"}
                    </h3>
                    <p className="text-sm text-gray-600">
                      {user?.email || "No email"}
                    </p>
                    <div className="flex items-center space-x-2 mt-1">
                      <Badge
                        variant={
                          user?.status === "active" ? "success" : "warning"
                        }
                      >
                        {user?.status || "Unknown"}
                      </Badge>
                      <span className="text-xs text-gray-500">
                        {user?.roles
                          ?.map((role) => role?.name)
                          .filter(Boolean)
                          .join(", ") || "No roles"}
                      </span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Button
                    size="sm"
                    variant="outline"
                    leftIcon={<Edit className="w-4 h-4" />}
                    onClick={() => setEditingUser(user)}
                  >
                    Upraviť
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    leftIcon={<Trash2 className="w-4 h-4" />}
                    onClick={() => handleDeleteUser(user.id)}
                    disabled={deleteUserMutation.isPending}
                  >
                    Zmazať
                  </Button>
                </div>
              </div>
            ))}
          </div>

          {filteredUsers.length === 0 && (
            <div className="text-center py-8">
              <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                {searchTerm
                  ? "Žiadni používatelia nevyhovujú vyhľadávaniu"
                  : "Žiadni používatelia"}
              </h3>
              <p className="text-gray-600">
                {searchTerm
                  ? "Skúste zmeniť vyhľadávací výraz"
                  : "Začnite pridaním prvého používateľa"}
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
