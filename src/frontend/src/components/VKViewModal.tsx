"use client";

import { useState } from "react";
import {
  X,
  Calendar,
  MapPin,
  Users,
  FileText,
  Clock,
  CheckCircle,
  AlertCircle,
  XCircle,
} from "lucide-react";
import { Card, CardContent, CardHeader } from "./ui/Card";
import { Button } from "./ui/Button";
import { Badge } from "./ui/Badge";
import { LoadingSpinner } from "./LoadingSpinner";
import { useVK } from "../hooks/api";
import { VKWithStats } from "../types/api";

interface VKViewModalProps {
  vkId: string;
  onClose: () => void;
  onEdit?: () => void;
}

export default function VKViewModal({
  vkId,
  onClose,
  onEdit,
}: VKViewModalProps) {
  const { data: vk, isLoading } = useVK(vkId);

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

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "active":
        return <CheckCircle className="w-4 h-4" />;
      case "draft":
        return <FileText className="w-4 h-4" />;
      case "completed":
        return <CheckCircle className="w-4 h-4" />;
      case "cancelled":
        return <XCircle className="w-4 h-4" />;
      default:
        return <AlertCircle className="w-4 h-4" />;
    }
  };

  const formatDate = (dateString: string | undefined) => {
    if (!dateString) return "N/A";
    return new Date(dateString).toLocaleDateString("sk-SK", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  };

  if (isLoading) {
    return (
      <div className="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50">
        <Card className="w-full max-w-2xl mx-4 bg-white/95 backdrop-blur-md shadow-2xl border-0">
          <CardContent className="p-6">
            <LoadingSpinner />
          </CardContent>
        </Card>
      </div>
    );
  }

  if (!vk) {
    return (
      <div className="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50">
        <Card className="w-full max-w-2xl mx-4 bg-white/95 backdrop-blur-md shadow-2xl border-0">
          <CardContent className="p-6 text-center">
            <p className="text-gray-600">VK not found</p>
            <Button onClick={onClose} className="mt-4">
              Close
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <Card className="w-full max-w-4xl max-h-[90vh] overflow-y-auto bg-white/95 backdrop-blur-md shadow-2xl border-0">
        <CardHeader className="pb-4">
          <div className="flex items-start justify-between">
            <div className="flex-1 min-w-0">
              <h2 className="text-2xl font-bold text-gray-900 mb-1">
                {vk.title}
              </h2>
              {vk.code && (
                <p className="text-sm text-gray-600 font-mono">{vk.code}</p>
              )}
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={onClose}
              className="p-2 ml-4 flex-shrink-0"
            >
              <X className="w-4 h-4" />
            </Button>
          </div>
        </CardHeader>

        <CardContent className="space-y-6">
          {(vk.start_date || vk.end_date) && (
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">
                Dátumy
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {vk.start_date && (
                  <div className="flex items-start space-x-3">
                    <Calendar className="w-5 h-5 text-gray-400 mt-0.5" />
                    <div>
                      <p className="text-sm font-medium text-gray-600">
                        Začiatok
                      </p>
                      <p className="text-gray-900">
                        {formatDate(vk.start_date)}
                      </p>
                    </div>
                  </div>
                )}

                {vk.end_date && (
                  <div className="flex items-start space-x-3">
                    <Calendar className="w-5 h-5 text-gray-400 mt-0.5" />
                    <div>
                      <p className="text-sm font-medium text-gray-600">
                        Koniec
                      </p>
                      <p className="text-gray-900">{formatDate(vk.end_date)}</p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {vk.header_json && Object.keys(vk.header_json).length > 0 && (
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">
                Vlastné polia
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {Object.entries(vk.header_json).map(([name, value]) => (
                  <div key={name} className="bg-gray-50 rounded-lg p-4">
                    <p className="text-sm font-medium text-gray-600">{name}</p>
                    <p className="text-gray-900 mt-1">{String(value)}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-3">
              Štatistiky
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-blue-50 rounded-lg p-4">
                <div className="flex items-center space-x-2">
                  <Users className="w-5 h-5 text-blue-600" />
                  <div>
                    <p className="text-sm font-medium text-blue-600">
                      Kandidáti
                    </p>
                    <p className="text-2xl font-bold text-blue-900">
                      {(vk as VKWithStats).candidate_count || 0}
                    </p>
                  </div>
                </div>
              </div>

              <div className="bg-green-50 rounded-lg p-4">
                <div className="flex items-center space-x-2">
                  <FileText className="w-5 h-5 text-green-600" />
                  <div>
                    <p className="text-sm font-medium text-green-600">Testy</p>
                    <p className="text-2xl font-bold text-green-900">
                      {(vk as VKWithStats).test_count || 0}
                    </p>
                  </div>
                </div>
              </div>

              <div className="bg-purple-50 rounded-lg p-4">
                <div className="flex items-center space-x-2">
                  <CheckCircle className="w-5 h-5 text-purple-600" />
                  <div>
                    <p className="text-sm font-medium text-purple-600">
                      Aktívne testy
                    </p>
                    <p className="text-2xl font-bold text-purple-900">
                      {(vk as VKWithStats).active_test_count || 0}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="border-t pt-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-600">
              <div>
                <p>
                  <span className="font-medium">Vytvorené:</span>{" "}
                  {formatDate(vk.created_at)}
                </p>
              </div>
              <div>
                <p>
                  <span className="font-medium">Naposledy upravené:</span>{" "}
                  {formatDate(vk.updated_at)}
                </p>
              </div>
            </div>
          </div>

          <div className="flex justify-end space-x-3 pt-4 border-t">
            <Button variant="outline" onClick={onClose}>
              Zavrieť
            </Button>
            {onEdit && <Button onClick={onEdit}>Upraviť VK</Button>}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
