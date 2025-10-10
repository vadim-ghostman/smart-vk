import React, { useState } from "react";
import { useTranslation } from "react-i18next";
import { VKHeader } from "../types";
import { format } from "date-fns";
import { sk } from "date-fns/locale";
import {
  Edit,
  Save,
  X,
  Building,
  MapPin,
  Calendar,
  User,
  CheckCircle,
  Clock,
  AlertCircle,
} from "lucide-react";
import { Button } from "./ui/Button";
import { Input } from "./ui/Input";
import { Card } from "./ui/Card";
import { Badge } from "./ui/Badge";

interface VKHeaderBannerProps {
  vk: VKHeader | null;
  onUpdate?: (updatedVK: VKHeader) => void;
}

export const VKHeaderBanner: React.FC<VKHeaderBannerProps> = ({
  vk,
  onUpdate,
}) => {
  const { t } = useTranslation();
  const [isEditing, setIsEditing] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [editedVK, setEditedVK] = useState<VKHeader | null>(null);

  if (!vk) {
    return null;
  }

  const handleEditClick = () => {
    setEditedVK({ ...vk });
    setEditDialogOpen(true);
  };

  const handleSave = () => {
    if (editedVK && onUpdate) {
      onUpdate(editedVK);
    }
    setEditDialogOpen(false);
    setIsEditing(false);
  };

  const handleCancel = () => {
    setEditedVK(null);
    setEditDialogOpen(false);
    setIsEditing(false);
  };

  const handleFieldChange = (
    field: keyof VKHeader,
    value: string | number | boolean,
  ) => {
    if (editedVK) {
      setEditedVK({ ...editedVK, [field]: value });
    }
  };

  const getStatusVariant = (status: string) => {
    switch (status) {
      case "active":
        return "success";
      case "draft":
        return "warning";
      case "completed":
        return "info";
      case "cancelled":
        return "error";
      default:
        return "default";
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case "active":
        return "Aktívne";
      case "draft":
        return "Návrh";
      case "completed":
        return "Dokončené";
      case "cancelled":
        return "Zrušené";
      default:
        return status;
    }
  };

  return (
    <>
      <Card className="bg-blue-600 text-white border-0 shadow-lg">
        <div className="flex justify-between items-start mb-6">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">{vk.title}</h1>
            {vk.subtitle && (
              <p className="text-blue-100 text-lg">{vk.subtitle}</p>
            )}
          </div>

          <div className="flex items-center gap-3">
            <Badge variant={getStatusVariant(vk.status)} className="text-sm">
              {getStatusLabel(vk.status)}
            </Badge>
            {vk.isEditable && (
              <Button
                variant="ghost"
                size="sm"
                onClick={handleEditClick}
                className="text-white hover:bg-blue-700"
                leftIcon={<Edit className="w-4 h-4" />}
              >
                Upraviť
              </Button>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="space-y-2">
            <div className="flex items-center text-blue-100 text-sm font-medium">
              <Building className="w-4 h-4 mr-2" />
              Organizácia
            </div>
            <p className="text-white font-semibold">{vk.organization}</p>
          </div>

          <div className="space-y-2">
            <div className="flex items-center text-blue-100 text-sm font-medium">
              <User className="w-4 h-4 mr-2" />
              Pozícia
            </div>
            <p className="text-white font-semibold">{vk.position}</p>
          </div>

          <div className="space-y-2">
            <div className="flex items-center text-blue-100 text-sm font-medium">
              <MapPin className="w-4 h-4 mr-2" />
              Miesto
            </div>
            <p className="text-white font-semibold">{vk.location}</p>
          </div>

          <div className="space-y-2">
            <div className="flex items-center text-blue-100 text-sm font-medium">
              <Calendar className="w-4 h-4 mr-2" />
              Dátum testu
            </div>
            <p className="text-white font-semibold">
              {format(vk.testDate, "dd.MM.yyyy", { locale: sk })}
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-6 pt-6 border-t border-blue-500">
          <div className="space-y-1">
            <p className="text-blue-100 text-sm">Dátum začiatku</p>
            <p className="text-white font-semibold">
              {format(vk.startDate, "dd.MM.yyyy", { locale: sk })}
            </p>
          </div>

          <div className="space-y-1">
            <p className="text-blue-100 text-sm">Dátum ukončenia</p>
            <p className="text-white font-semibold">
              {format(vk.endDate, "dd.MM.yyyy", { locale: sk })}
            </p>
          </div>

          <div className="space-y-1">
            <p className="text-blue-100 text-sm">Termín prihlášky</p>
            <p className="text-white font-semibold">
              {format(vk.applicationDeadline, "dd.MM.yyyy", { locale: sk })}
            </p>
          </div>
        </div>
      </Card>

      {editDialogOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex items-center justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
            <div
              className="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity"
              onClick={handleCancel}
            ></div>

            <div className="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-lg sm:w-full">
              <div className="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-medium text-gray-900">
                    Upraviť hlavičku výberového konania
                  </h3>
                  <button
                    onClick={handleCancel}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>

                <div className="space-y-4">
                  <Input
                    label="Názov"
                    value={editedVK?.title || ""}
                    onChange={(e) => handleFieldChange("title", e.target.value)}
                  />

                  <Input
                    label="Podnázov"
                    value={editedVK?.subtitle || ""}
                    onChange={(e) =>
                      handleFieldChange("subtitle", e.target.value)
                    }
                  />

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Input
                      label="Organizácia"
                      value={editedVK?.organization || ""}
                      onChange={(e) =>
                        handleFieldChange("organization", e.target.value)
                      }
                    />

                    <Input
                      label="Pozícia"
                      value={editedVK?.position || ""}
                      onChange={(e) =>
                        handleFieldChange("position", e.target.value)
                      }
                    />
                  </div>

                  <Input
                    label="Miesto"
                    value={editedVK?.location || ""}
                    onChange={(e) =>
                      handleFieldChange("location", e.target.value)
                    }
                  />
                </div>
              </div>

              <div className="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
                <Button
                  onClick={handleSave}
                  className="w-full sm:w-auto sm:ml-3"
                  leftIcon={<Save className="w-4 h-4" />}
                >
                  Uložiť
                </Button>
                <Button
                  variant="outline"
                  onClick={handleCancel}
                  className="w-full sm:w-auto mt-3 sm:mt-0"
                  leftIcon={<X className="w-4 h-4" />}
                >
                  Zrušiť
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
};
