package org.example;

import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.Locale;
import java.util.Random;

public class Main {
    public static void main(String[] args) {

        String estrategiaAlgoritmo = "BASELINE";
        long ramDaVm = 1000;
        String nivelCongestionamento = "MEDIO";
        String padraoTrafego = "ESTAVEL";

        try {
            String comandoCompleto = Files.readString(Paths.get("config.txt")).trim();
            String[] partes = comandoCompleto.split(",");
            estrategiaAlgoritmo = partes[0];
            ramDaVm = Long.parseLong(partes[1]);
            if (partes.length > 2) nivelCongestionamento = partes[2];
            if (partes.length > 3) padraoTrafego = partes[3];
        } catch (Exception e) {
            System.out.println("[AVISO] Arrancar com valores padrão.");
        }

        Random rand = new Random();

        // 1. CÁLCULO DE SENSIBILIDADE: CONGESTIONAMENTO (Largura de Banda)
        double fatorRedeBase;
        if (nivelCongestionamento.equals("BAIXO")) fatorRedeBase = 0.9 + (rand.nextDouble() * 0.1); // 900-1000 MBps
        else if (nivelCongestionamento.equals("MEDIO")) fatorRedeBase = 0.7 + (rand.nextDouble() * 0.2); // 700-900 MBps
        else if (nivelCongestionamento.equals("ALTO")) fatorRedeBase = 0.4 + (rand.nextDouble() * 0.3); // 400-700 MBps
        else fatorRedeBase = 0.2 + (rand.nextDouble() * 0.2); // EXTREMO: 200-400 MBps

        double larguraBandaMBps = 1000.0 * fatorRedeBase;
        double tempoTransferenciaEstimado = ramDaVm / larguraBandaMBps;
        double tempoExplosao = 4.5 + (rand.nextDouble() * 1.0);

        // 2. CÁLCULO DE SENSIBILIDADE: PADRÃO DE TRÁFEGO (Caos afeta a precisão da IA)
        double probErroArima = 0.1;
        double probErroDT = 0.05;
        if (padraoTrafego.equals("PICOS")) { probErroArima = 0.45; probErroDT = 0.20; }
        else if (padraoTrafego.equals("CAOS")) { probErroArima = 0.70; probErroDT = 0.60; }

        boolean migracaoIniciada = false;
        boolean sucessoSla = false;
        int falsosPositivos = 0;
        double overheadAlgoritmoMs = 0.0;
        double tempoDisparoAlarme = 0.0;

        System.out.println("=== MOTOR DE ANÁLISE DE SENSIBILIDADE ===");
        System.out.printf("Restrições Físicas: Congestionamento %s | Padrão: %s%n", nivelCongestionamento, padraoTrafego);
        System.out.printf("Velocidade Atual da Rede: %.0f MBps%n", larguraBandaMBps);
        System.out.printf("Hora exata da falha de hardware: %.2fs%n", tempoExplosao);
        System.out.println("---------------------------------------------------------");

        if (estrategiaAlgoritmo.equals("BASELINE")) {
            overheadAlgoritmoMs = 0.5;
            tempoDisparoAlarme = tempoExplosao - 0.1;
            migracaoIniciada = true;
            sucessoSla = false;

            System.out.println("[0.00s] Servidor Primário a processar (Sem IA)...");
            System.out.printf(Locale.US, "[%.2fs] [EXPLOSÃO] O servidor colapsou!%n", tempoExplosao);
            System.out.println(">> FATAL: SLA violado.");
        }
        else if (estrategiaAlgoritmo.equals("ARIMA")) {
            overheadAlgoritmoMs = 15.4;

            if (rand.nextDouble() < probErroArima) {
                falsosPositivos = 1;
                System.out.println("[1.20s] [ARIMA] FALSO POSITIVO: O padrão '" + padraoTrafego + "' confundiu o modelo. Migração desnecessária!");
            }

            tempoDisparoAlarme = tempoExplosao - tempoTransferenciaEstimado - 0.5;
            if (tempoDisparoAlarme < 0.1) tempoDisparoAlarme = 0.1;

            double tempoFim = tempoDisparoAlarme + tempoTransferenciaEstimado + (overheadAlgoritmoMs/1000);
            migracaoIniciada = true;

            System.out.printf(Locale.US, "[%.2fs] A iniciar transferência de %d MB...%n", tempoDisparoAlarme, ramDaVm);

            if (tempoFim <= tempoExplosao) {
                sucessoSla = true;
                System.out.println(">> SUCESSO: O ARIMA aguentou o nível de stress da rede.");
            } else {
                sucessoSla = false;
                System.out.printf(Locale.US, "[%.2fs] [EXPLOSÃO] A rede estrangulou a transferência!%n", tempoExplosao);
                System.out.println(">> FATAL: Falha crítica na entrega.");
            }
        }
        else if (estrategiaAlgoritmo.equals("DT")) {
            overheadAlgoritmoMs = 2.3;
            falsosPositivos = 0;

            if (rand.nextDouble() < probErroDT) {
                System.out.println("[0.00s] Árvore de Decisão a processar...");
                System.out.println("[...] [DT] OVERFITTING: O modelo bloqueou perante o padrão '" + padraoTrafego + "'!");
                tempoDisparoAlarme = tempoExplosao - 0.5;
            } else {
                System.out.println("[0.00s] Árvore de Decisão a processar...");
                tempoDisparoAlarme = tempoExplosao - tempoTransferenciaEstimado - (overheadAlgoritmoMs/1000) - 0.2;
            }

            if (tempoDisparoAlarme < 0.1) tempoDisparoAlarme = 0.1;

            double tempoFim = tempoDisparoAlarme + tempoTransferenciaEstimado + (overheadAlgoritmoMs/1000);
            migracaoIniciada = true;

            System.out.printf(Locale.US, "[%.2fs] A iniciar transferência...%n", tempoDisparoAlarme);

            if (tempoFim <= tempoExplosao) {
                sucessoSla = true;
                System.out.println(">> SUCESSO: A Árvore de Decisão não quebrou com a pressão.");
            } else {
                sucessoSla = false;
                System.out.printf(Locale.US, "[%.2fs] [EXPLOSÃO] A VM não conseguiu escapar!%n", tempoExplosao);
                System.out.println(">> FATAL: Decisão tardia ou rede demasiado lenta.");
            }
        }
        else {
            overheadAlgoritmoMs = 85.2;
            falsosPositivos = 0;

            tempoDisparoAlarme = tempoExplosao - tempoTransferenciaEstimado - (overheadAlgoritmoMs/1000) - 0.8;
            if (tempoDisparoAlarme < 0.1) tempoDisparoAlarme = 0.1;

            double tempoFim = tempoDisparoAlarme + tempoTransferenciaEstimado + (overheadAlgoritmoMs/1000);
            migracaoIniciada = true;

            System.out.println("[0.00s] Random Forest a modelar o Caos de Rede (Alta CPU)...");
            System.out.printf(Locale.US, "[%.2fs] ALARME PREDITIVO ACIONADO!%n", tempoDisparoAlarme);

            if (tempoFim <= tempoExplosao) {
                sucessoSla = true;
                System.out.printf(Locale.US, "[%.2fs] Transferência concluída com segurança!%n", tempoFim);
                System.out.printf(Locale.US, "[%.2fs] [EXPLOSÃO] Servidor original falhou.%n", tempoExplosao);
                System.out.println(">> SUCESSO: A Inteligência Artificial superior neutralizou a crise.");
            } else {
                // Se a rede estiver no nível "Extremo", é fisicamente impossível salvar a VM, mesmo com a IA perfeita.
                sucessoSla = false;
                System.out.printf(Locale.US, "[%.2fs] [EXPLOSÃO] O hardware cedeu antes da migração terminar.%n", tempoExplosao);
                System.out.println(">> FATAL (Física): A rede estava asfixiada demais. Nem a IA perfeita salva o impossível.");
            }
        }

        double energiaH0 = tempoExplosao * 250.0;
        double energiaH1 = migracaoIniciada ? (sucessoSla ? tempoExplosao * 250.0 : tempoExplosao * 200.0) : 250.0;

        double energiaTotal = energiaH0 + energiaH1;
        energiaTotal += (overheadAlgoritmoMs * 0.05);

        int migrationCount = migracaoIniciada ? 1 + falsosPositivos : 0;
        double networkOverhead = migracaoIniciada ? ramDaVm * (1 + falsosPositivos) : 0.0;
        double downtime = sucessoSla ? 0.35 : 0.0;
        String statusSlaStr = sucessoSla ? "SUCCESS" : "FAILED";

        try (FileWriter fw = new FileWriter("resultados.csv");
             PrintWriter pw = new PrintWriter(fw)) {
            pw.println("TempoExecucao,EnergiaDesperdicada,StatusSLA,Estrategia,MigrationCount,NetworkOverhead,Downtime,OverheadAlgoritmoMs,FalsosPositivos,VelocidadeRede");
            pw.printf(Locale.US, "%.2f,%.2f,%s,%s,%d,%.2f,%.2f,%.2f,%d,%.2f%n",
                    tempoExplosao, energiaTotal, statusSlaStr, estrategiaAlgoritmo, migrationCount, networkOverhead, downtime, overheadAlgoritmoMs, falsosPositivos, larguraBandaMBps);
        } catch (IOException e) {
            System.err.println("Erro ao escrever CSV: " + e.getMessage());
        }
    }
}