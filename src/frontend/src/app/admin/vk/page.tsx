"use client";

import React from "react";
import { Plus, Search, Filter, MoreHorizontal } from "lucide-react";
import { Card, CardContent, CardHeader } from "../../../components/ui/Card";
import { Button } from "../../../components/ui/Button";
import { Input } from "../../../components/ui/Input";
import { Badge } from "../../../components/ui/Badge";

export default function VKManagementPage() {
  const vks = [
    {
      id: "VK/2025/001",
      title: "Výberové konanie na pozíciu IT špecialista",
      organization: "Ministerstvo vnútra SR",
      status: "active",
      applicants: 24,
      startDate: "2025-01-15",
      endDate: "2025-02-15",
    },
    {
      id: "VK/2025/002",
      title: "Výberové konanie na pozíciu úradník",
      organization: "Úrad vlády SR",
      status: "draft",
      applicants: 0,
      startDate: "2025-02-01",
      endDate: "2025-03-01",
    },
  ];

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
        <Button leftIcon={<Plus className="w-4 h-4" />}>
          Vytvoriť nové VK
        </Button>
      </div>

      <Card>
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <Input
                placeholder="Hľadať VK..."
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
        {vks.map((vk) => (
          <Card key={vk.id} className="hover:shadow-lg transition-shadow">
            <CardContent className="p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-900 mb-1">
                    {vk.title}
                  </h3>
                  <p className="text-sm text-gray-600">{vk.organization}</p>
                </div>
                <div className="flex items-center space-x-2">
                  <Badge variant={getStatusVariant(vk.status)}>
                    {getStatusLabel(vk.status)}
                  </Badge>
                  <button className="p-1 text-gray-400 hover:text-gray-600">
                    <MoreHorizontal className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <div className="space-y-2 mb-4">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">ID:</span>
                  <span className="font-medium">{vk.id}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Prihlásení:</span>
                  <span className="font-medium">{vk.applicants}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Začiatok:</span>
                  <span className="font-medium">{vk.startDate}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Koniec:</span>
                  <span className="font-medium">{vk.endDate}</span>
                </div>
              </div>

              <div className="flex space-x-2">
                <Button variant="outline" size="sm" className="flex-1">
                  Upraviť
                </Button>
                <Button size="sm" className="flex-1">
                  Zobraziť
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="border-dashed border-2 border-gray-300">
        <CardContent className="p-8 text-center">
          <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center mx-auto mb-4">
            <Plus className="w-6 h-6 text-gray-400" />
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Vytvorte svoje prvé VK
          </h3>
          <p className="text-gray-600 mb-4">
            Začnite vytvorením nového výberového konania pre vašu organizáciu.
          </p>
          <Button leftIcon={<Plus className="w-4 h-4" />}>
            Vytvoriť nové VK
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
