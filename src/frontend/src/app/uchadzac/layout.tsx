"use client";

import React from "react";
import { AppShell } from "../../components/AppShell";
import { VKHeaderBanner } from "../../components/VKHeaderBanner";
import { useAppState } from "../../hooks/useAppState";

export default function UchadzacLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { selectedVK, updateVK } = useAppState();

  return (
    <AppShell>
      <VKHeaderBanner vk={selectedVK} onUpdate={updateVK} />
      {children}
    </AppShell>
  );
}
