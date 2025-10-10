"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { yupResolver } from "@hookform/resolvers/yup";
import * as yup from "yup";
import { useCreateVK, useOrganizations } from "../../hooks/api";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import { Card, CardContent, CardHeader } from "../ui/Card";
import { LoadingSpinner } from "../LoadingSpinner";
import { CustomHeaderField } from "../../types/api";
import { Plus, X } from "lucide-react";

const schema = yup.object({
  title: yup.string().required("Title is required"),
  code: yup.string(),
  organization_id: yup.string().required("Organization is required"),
  start_date: yup.string(),
  end_date: yup.string(),
});

type FormData = yup.InferType<typeof schema>;

interface CreateVKFormProps {
  onSuccess?: () => void;
  onCancel?: () => void;
}

export default function CreateVKForm({
  onSuccess,
  onCancel,
}: CreateVKFormProps) {
  const { data: organizations, isLoading: orgsLoading } = useOrganizations();
  const createVKMutation = useCreateVK();
  const [customFields, setCustomFields] = useState<CustomHeaderField[]>([]);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormData>({
    resolver: yupResolver(schema) as any,
  });

  const addCustomField = () => {
    setCustomFields([...customFields, { name: "", value: "" }]);
  };

  const removeCustomField = (index: number) => {
    setCustomFields(customFields.filter((_, i) => i !== index));
  };

  const updateCustomField = (
    index: number,
    field: Partial<CustomHeaderField>,
  ) => {
    const updated = [...customFields];
    updated[index] = { ...updated[index], ...field };
    setCustomFields(updated);
  };

  const onSubmit = async (data: FormData) => {
    try {
      const headerJson: Record<string, any> = {};
      customFields.forEach((field) => {
        if (field.name && field.value) {
          headerJson[field.name] = field.value;
        }
      });

      const vkData = {
        ...data,
        header_json: headerJson,
      };

      await createVKMutation.mutateAsync(vkData);
      onSuccess?.();
    } catch (error) {
      console.error("Failed to create VK:", error);
    }
  };

  if (orgsLoading) {
    return <LoadingSpinner />;
  }

  return (
    <Card>
      <CardHeader>
        <h2 className="text-xl font-semibold">Create New VK</h2>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* Basic Information */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-900">
              Základné informácie
            </h3>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Názov VK *
              </label>
              <Input
                {...register("title")}
                placeholder="Zadajte názov výberového konania"
                error={errors.title?.message}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Kód VK
              </label>
              <Input
                {...register("code")}
                placeholder="Zadajte kód VK (voliteľné)"
                error={errors.code?.message}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Organizácia *
              </label>
              <select
                {...register("organization_id")}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="">Vyberte organizáciu</option>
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

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Dátum začiatku
                </label>
                <Input
                  type="date"
                  {...register("start_date")}
                  error={errors.start_date?.message}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Dátum konca
                </label>
                <Input
                  type="date"
                  {...register("end_date")}
                  error={errors.end_date?.message}
                />
              </div>
            </div>
          </div>

          {/* Custom Header Fields */}
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900">
                Vlastné polia
              </h3>
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={addCustomField}
                leftIcon={<Plus className="w-4 h-4" />}
              >
                Pridať pole
              </Button>
            </div>

            {customFields.map((field, index) => (
              <div
                key={index}
                className="grid grid-cols-1 md:grid-cols-2 gap-4 p-4 border border-gray-200 rounded-lg"
              >
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Názov poľa
                  </label>
                  <Input
                    value={field.name}
                    onChange={(e) =>
                      updateCustomField(index, { name: e.target.value })
                    }
                    placeholder="Napríklad: Pozícia, Lokalita, Špecializácia"
                  />
                </div>
                <div className="flex items-end space-x-2">
                  <div className="flex-1">
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Hodnota
                    </label>
                    <Input
                      value={field.value}
                      onChange={(e) =>
                        updateCustomField(index, { value: e.target.value })
                      }
                      placeholder="Hodnota poľa"
                    />
                  </div>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => removeCustomField(index)}
                    className="p-2"
                  >
                    <X className="w-4 h-4" />
                  </Button>
                </div>
              </div>
            ))}

            {customFields.length === 0 && (
              <div className="text-center py-8 text-gray-500">
                <p>
                  Žiadne vlastné polia. Kliknite na "Pridať pole" pre pridanie
                  vlastných polí.
                </p>
              </div>
            )}
          </div>

          <div className="flex justify-end space-x-3 pt-4">
            <Button type="button" variant="outline" onClick={onCancel}>
              Cancel
            </Button>
            <Button type="submit" disabled={createVKMutation.isPending}>
              {createVKMutation.isPending ? "Creating..." : "Create VK"}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
