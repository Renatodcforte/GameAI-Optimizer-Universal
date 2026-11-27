# GAMEAI OPTIMIZER UNIVERSAL - v0.3.0

## Objetivo
Aplicativo Windows 10/11 x64 para detectar jogos em execução e monitorar uso geral de CPU, RAM, disco e consumo de CPU dos processos identificados como jogos.

## Importante sobre esta versão
Esta é uma primeira versão funcional (MVP). Ela **não** mede FPS, temperatura, clock, potência ou VRAM de forma universal e ainda não aplica otimizações. Essas funções exigem módulos específicos por fabricante/API e serão adicionadas em etapas, após validação.

A detecção de jogos usa heurísticas por nome/caminho e pode não reconhecer alguns títulos. Não injeta código nos jogos e não modifica arquivos/configurações.

## Compilar sem instalar Python no computador de destino
1. Crie um repositório no GitHub.
2. Envie todos os arquivos desta pasta para a raiz do repositório.
3. Abra a aba **Actions**.
4. Selecione **Build GameAI Optimizer Universal**.
5. Clique em **Run workflow**.
6. Ao terminar, abra a execução e baixe o artefato `GameAI_Optimizer_Universal-Windows-x64`.

O artefato contém `GameAI_Optimizer_Universal.exe`, compilado para Windows 64 bits. Python é usado somente pelo GitHub durante a compilação.

## Execução local para desenvolvimento
Python 3.11+:
```bash
python -m pip install -r requirements.txt
python main.py
```

## Próximas etapas
- Telemetria GPU AMD/NVIDIA/Intel.
- FPS e frametime por captura externa compatível.
- Histórico de stutter e relatórios.
- Perfis por jogo.
- Módulo de recomendações; ajustes somente com confirmação explícita.
- Integração opcional com IA local.
