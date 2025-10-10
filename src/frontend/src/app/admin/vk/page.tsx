"use client";

import React, { useState } from "react";
import {
  Plus,
  Search,
  Filter,
  MoreHorizontal,
  Edit,
  Trash2,
  Eye,
} from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";
import { Input } from "../../../components/ui/Input";
import { useVKs, useDeleteVK } from "../../../hooks/api";
import { LoadingSpinner } from "../../../components/LoadingSpinner";
import CreateVKForm from "../../../components/forms/CreateVKForm";
import UpdateVKForm from "../../../components/forms/UpdateVKForm";
import VKViewModal from "../../../components/VKViewModal";

export default function VKManagementPage() {
  const { data: vks, isLoading } = useVKs();
  const deleteVKMutation = useDeleteVK();
  const [searchTerm, setSearchTerm] = useState("");
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [showUpdateForm, setShowUpdateForm] = useState(false);
  const [showViewModal, setShowViewModal] = useState(false);
  const [selectedVKId, setSelectedVKId] = useState<string | null>(null);

  const filteredVKs =
    vks?.filter(
      (vk) =>
        vk.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (vk.code && vk.code.toLowerCase().includes(searchTerm.toLowerCase())) ||
        (vk.header_json &&
          Object.values(vk.header_json).some((value) =>
            String(value).toLowerCase().includes(searchTerm.toLowerCase()),
          )),
    ) || [];

  const handleDeleteVK = async (vkId: string) => {
    if (confirm("Are you sure you want to delete this VK?")) {
      try {
        await deleteVKMutation.mutateAsync(vkId);
      } catch (error) {
        console.error("Failed to delete VK:", error);
      }
    }
  };

  const handleEditVK = (vkId: string) => {
    setSelectedVKId(vkId);
    setShowUpdateForm(true);
  };

  const handleViewVK = (vkId: string) => {
    setSelectedVKId(vkId);
    setShowViewModal(true);
  };

  const handleCloseUpdateForm = () => {
    setShowUpdateForm(false);
    setSelectedVKId(null);
  };

  const handleCloseViewModal = () => {
    setShowViewModal(false);
    setSelectedVKId(null);
  };

  const handleEditFromView = () => {
    setShowViewModal(false);
    setShowUpdateForm(true);
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Správa výberových konaní
            </h1>
            <p className="text-gray-600">
              Vytvárajte a spravujte výberové konania
            </p>
          </div>
        </div>
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Správa výberových konaní
          </h1>
          <p className="text-gray-600">
            Vytvárajte a spravujte výberové konania
          </p>
        </div>
        <Button
          leftIcon={<Plus className="w-4 h-4" />}
          onClick={() => setShowCreateForm(true)}
        >
          Vytvoriť nové VK
        </Button>
      </div>

      {showCreateForm && (
        <CreateVKForm
          onSuccess={() => {
            setShowCreateForm(false);
          }}
          onCancel={() => setShowCreateForm(false)}
        />
      )}

      <Card>
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <Input
                placeholder="Hľadať VK..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                leftIcon={<Search className="w-4 h-4" />}
              />
            </div>
            <Button variant="outline" leftIcon={<Filter className="w-4 h-4" />}>
              Filtre
            </Button>
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
        {filteredVKs.map((vk) => (
          <Card key={vk.id} className="hover:shadow-lg transition-shadow">
            <CardContent className="p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-900 mb-1">
                    {vk.title}
                  </h3>
                  {vk.code && (
                    <p className="text-sm text-gray-600 font-mono">{vk.code}</p>
                  )}
                </div>
                <div className="flex items-center space-x-2">
                  <button className="p-1 text-gray-400 hover:text-gray-600">
                    <MoreHorizontal className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <div className="space-y-2 mb-4">
                {vk.code && (
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Kód:</span>
                    <span className="font-medium font-mono text-xs">
                      {vk.code}
                    </span>
                  </div>
                )}
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Kandidáti:</span>
                  <span className="font-medium">{vk.candidate_count}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Testy:</span>
                  <span className="font-medium">{vk.test_count}</span>
                </div>
                {vk.start_date && (
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Začiatok:</span>
                    <span className="font-medium">
                      {new Date(vk.start_date).toLocaleDateString()}
                    </span>
                  </div>
                )}
                {vk.end_date && (
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Koniec:</span>
                    <span className="font-medium">
                      {new Date(vk.end_date).toLocaleDateString()}
                    </span>
                  </div>
                )}
                {vk.header_json && Object.keys(vk.header_json).length > 0 && (
                  <div className="mt-2 pt-2 border-t border-gray-200">
                    <p className="text-xs text-gray-500 mb-1">Vlastné polia:</p>
                    <div className="space-y-1">
                      {Object.entries(vk.header_json)
                        .slice(0, 2)
                        .map(([name, value]) => (
                          <div
                            key={name}
                            className="flex justify-between text-xs"
                          >
                            <span className="text-gray-500">{name}:</span>
                            <span className="font-medium truncate ml-2">
                              {String(value)}
                            </span>
                          </div>
                        ))}
                      {Object.keys(vk.header_json).length > 2 && (
                        <p className="text-xs text-gray-400">
                          +{Object.keys(vk.header_json).length - 2} ďalších
                        </p>
                      )}
                    </div>
                  </div>
                )}
              </div>

              <div className="flex space-x-2">
                <Button
                  variant="outline"
                  size="sm"
                  className="flex-1"
                  leftIcon={<Edit className="w-4 h-4" />}
                  onClick={() => handleEditVK(vk.id)}
                >
                  Upraviť
                </Button>
                <Button
                  size="sm"
                  className="flex-1"
                  leftIcon={<Eye className="w-4 h-4" />}
                  onClick={() => handleViewVK(vk.id)}
                >
                  Zobraziť
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => handleDeleteVK(vk.id)}
                  disabled={deleteVKMutation.isPending}
                  leftIcon={<Trash2 className="w-4 h-4" />}
                >
                  Zmazať
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {filteredVKs.length === 0 && (
        <Card className="border-dashed border-2 border-gray-300">
          <CardContent className="p-8 text-center">
            <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center mx-auto mb-4">
              <Plus className="w-6 h-6 text-gray-400" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              {searchTerm
                ? "Žiadne VK nevyhovujú vyhľadávaniu"
                : "Vytvorte svoje prvé VK"}
            </h3>
            <p className="text-gray-600 mb-4">
              {searchTerm
                ? "Skúste zmeniť vyhľadávací výraz"
                : "Začnite vytvorením nového výberového konania pre vašu organizáciu."}
            </p>
            <Button
              leftIcon={<Plus className="w-4 h-4" />}
              onClick={() => setShowCreateForm(true)}
            >
              Vytvoriť nové VK
            </Button>
          </CardContent>
        </Card>
      )}

      {showUpdateForm && selectedVKId && (
        <div className="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="w-full max-w-4xl max-h-[90vh] overflow-y-auto">
            <div className="bg-white/95 backdrop-blur-md shadow-2xl rounded-lg border-0">
              <UpdateVKForm
                vkId={selectedVKId}
                onSuccess={handleCloseUpdateForm}
                onCancel={handleCloseUpdateForm}
              />
            </div>
          </div>
        </div>
      )}

      {showViewModal && selectedVKId && (
        <VKViewModal
          vkId={selectedVKId}
          onClose={handleCloseViewModal}
          onEdit={handleEditFromView}
        />
      )}
    </div>
  );
}
