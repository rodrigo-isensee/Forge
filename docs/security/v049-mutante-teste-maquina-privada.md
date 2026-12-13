---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-teste-maquina-privada
commit: 4931f06df2de3bb00e0819fcce9c69ed1074803a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1435, ambiente do forge-mutante por lista positiva nos testes, E1.1868)

Escopo lido: diff `4c23d947..4931f06d` (`tests/test_forge_mutante.py`, fragmento de changelog); depois de 4931f06d, só os commits de parecer e0ab7d9d (review) e 378ba9ce (QA), sem código. Leitura de apoio: `bin/forge-mutante:221-330` (ambiente da cópia e executor) e `:1745-1762` (pedido da vez).

- ci: 4931f06df2de3bb00e0819fcce9c69ed1074803a verde

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0 · informativa 1 (fora do delta, vira cartão).

Veredito: aprovado. Os três ataques do brief falharam no código do delta.

## Gatilhos
Gatilhos: segredos e configuração (ambiente e credencial de quem roda o teste repassados ao forge-mutante).

## Ataques do brief

1. **Variável do ambiente do dono vazando para o forge-mutante.** `ambiente_isolado` (`tests/test_forge_mutante.py:31-41`) monta o ambiente por lista positiva: de fora só entra `PATH`; o resto é fixo ou privado, e o `**extra` só recebe valores do próprio teste (`TMPDIR`, `FORGE_ENTRADA`, `FORGE_PROC`, `FORGE_NPROC`, em `:428`, `:866`, `:2398`). Sonda 1: com `os.environ` sujo (`FORGE_MAQUINA`, `HOME`, `PYTHONPATH`, `PYTHONSTARTUP`, `PYTHONHOME`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, um par `GIT_CONFIG_*` com `core.hooksPath`, duas variáveis de token com valor falso, `SSH_AUTH_SOCK`, `CLAUDE_PROJECT_DIR`, `FORGE_ENTRADA`, `LD_PRELOAD`, `XDG_CONFIG_HOME`), nenhum valor de fora passou; os pares `GIT_CONFIG_*` saem só os três de `sem_manutencao`. Sonda 2: as classes tocadas (`Execucao`, `Cobertura`, `MedidaDaVagaPesada`, 126 testes, OK) rodaram com `PYTHONPATH` apontado a um `sitecustomize.py` plantado que grava a linha de comando de todo processo do interpretador que o carrega: 0 marcas de processo forge-mutante (só a do próprio executor de testes). Controle da sonda: a mesma rodada sobre `DiffDeTextoGrande` (fora do delta) deu 1 marca do `forge-mutante --executar`, o detector funciona. Falhou.
2. **HOME ou FORGE_MAQUINA reais alcançados pelo teste.** `HOME` e `FORGE_MAQUINA` vão para `<tmp>/casa` e `<tmp>/maquina` (`:37-38`); `Cobertura.rodar` usa uma pasta temporária própria fora do repositório (`:1051-1053`). Sonda 3: teste de brinquedo que grava o `HOME` visto pela rodada, com `HOME` e `FORGE_MAQUINA` de fora apontados a sentinelas: `HOME` visto = `<tmp>/casa`, a sentinela de `FORGE_MAQUINA` não foi criada, a máquina privada foi (rc 0). O teste novo (`:431-442`) prova o mesmo pelo lado positivo (a vez passou pela `<tmp>/maquina`, sem "semáforo indisponível"). Falhou.
3. **Interpretador sem -I carregando módulo plantado.** As chamadas do delta (`:427`, `:829`, `:1053`) rodam sem `-I`, mas o ambiente não traz `PYTHON*` nem o `HOME` real (o site do usuário aponta à pasta privada vazia), e o `sys.path[0]` é a pasta `bin/` da própria cópia, não a pasta corrente. Sonda 4: `sitecustomize.py`, `usercustomize.py`, `json.py`, `subprocess.py`, `tempfile.py` e `shutil.py` plantados e commitados no repositório de brinquedo (pasta corrente do forge-mutante e conteúdo da cópia que ele monta), com as 52 rodadas de `Execucao`: 0 marcas, no principal e no executor. Plantar em `bin/` da cópia é escrever o próprio forge-mutante, sem fronteira. Falhou.

## Detalhe dos achados

Nenhum achado no delta. Mitigações AR-3 (lista negativa) e AR-5 (sem -I em caminho que decide) de `docs/engineering/achados-recorrentes.md` conferidas: a lista é positiva e o caminho sem `-I` não decide nem herda `PYTHON*`.

Cartão (fora do delta, informativa, G1.2): `tests/test_forge_mutante.py:2438` (`DiffDeTextoGrande.executar`) roda o forge-mutante sem `-I` e sem `env=`, herdando o ambiente inteiro de quem roda (provado pelo controle da Sonda 2); `:1910` (`Conferir.conferir`) usa `AMBIENTE`, com `HOME` e `FORGE_MAQUINA` reais (com `-I`). Não explorável: quem controla o ambiente de quem roda a suíte já executa código com o mesmo usuário; o risco é de isolamento (AR-4), não de fronteira. Correção mínima: `env=ambiente_isolado(d)` em `:2438` e `env=ambiente_isolado(self.dir.parent)` ou pasta temporária em `:1910`, mais `-I` em `:2438`. Esforço P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, as quatro sondas acima (biblioteca padrão, em pasta temporária) e o CI do head. A suíte inteira é a do CI; nenhuma linha de suíte local.
