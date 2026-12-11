---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vagas-disparados
commit: 4d4aacc27500925a10f072bf95f709bab58eaa93
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049-vagas-disparados (E1.1569, PR 1407)

Diff `e6738ce2..4d4aacc2`: `bin/forge_disparados.py` (novo), `tests/test_forge_disparados.py`, a spec `tests/mutantes/v049-vagas-disparados.json`, a linha do índice e o fragmento do changelog. Sem workflow, dependência, segredo nem escrita: só leitura do `agentes.json` pelo hook `agentes`, sem tocar `hooks/`.

## Gatilhos
Gatilhos: controle do Forge que decide o que conta como brief disparado (o H1b o usará para não disparar de novo); ataques 1 a 10 da seção 3 de `docs/arquitetura/v049-vagas-cheias-cortes.md` (raiz de pedidos).

## Ataques (desenho, seção 3)
- **1 (estado ilegível: link, FIFO, acima de 1 MiB, fundo, quebrado, raiz lista):** fechado. `bin/forge_disparados.py:50-53` devolve None no `EstadoIlegivel`; a leitura é a do hook (`hooks/agentes.py:561-591`, `O_NOFOLLOW` e `O_NONBLOCK`, `S_ISREG` no fd, teto de bytes e de aninhamento). Teste `test_t8_estado_ilegivel_da_none` (seis formas).
- **2 (registro forjado):** fechado por `briefs_validos` (`hooks/agentes.py:773-778`, `BRIEF_GRAVAVEL` e `HASH_GRAVAVEL` em `fullmatch`). Teste `test_t5_registro_forjado_fica_fora`.
- **3, 4, 5, 7 (reselo, lixo, `Cobre:` parcial, interrompido):** fechados; `test_t2`, `test_t6` (dois), `test_t7` (três), `test_t4`.
- **6 (teto de 256):** fechado. `:54-57` conta a união já sem repetição e devolve None acima do teto, nunca os 256 primeiros; `test_t10` prova 256 passa e 300 dá None.
- **8 (sem diretório comum):** fechado no clone do Forge; `test_t11` (dois, um com `.git` forjado).
- **9 (sem rede e sem git) e o critério "dúvida nunca vira lista parcial":** aberto fora do clone do Forge (A1).
- **10 (HOME e raiz temporários):** fechado; `Base.setUp`.
- **Symlink:** o arquivo final não é seguido; as pastas acima dele (`.git/forge/run`) só se trocam com escrita no `.git`, quem já tem isso não ganha nada aqui. Sem achado.

## Achados
- A1 (bloqueante) bin/forge_disparados.py:47 · Em projeto, arquivo_de_estado chama git (Hook.copia_principal, hooks/_comum.py:2765); se o git falha, cai na raiz da worktree, o agentes.json some e o em-voo vira [] em vez de None (S1); fere o ataque 9 e o critério de parada; T12 só cobre o clone do Forge.

## Sondas
- S1 · worktree de projeto (`.forge/versao`), agentes.json com 1 brief na cópia principal, `mock.patch.object(_comum, "git", return_value=(128, ""))`, `ler_disparados(wt, [], set())` · espera: None · obtido: []

## Detalhe dos achados
**A1.** Evidência: `bin/forge_disparados.py:47` chama `agentes.arquivo_de_estado(raiz)`; fora do clone do Forge ele vai a `Hook.copia_principal()` (`hooks/agentes.py:1098-1100`), que roda `git rev-parse --git-common-dir` (`hooks/_comum.py:2765`) e, com código diferente de 0, devolve a própria raiz (`:2770`). Numa worktree de projeto, o arquivo lido passa a ser `<worktree>/.forge/run/agentes.json`, que não existe; `ler_estado` o dá como começo legítimo (`{"agentes": []}`) e a lista sai sem os briefs em voo. Sonda S1 reproduzida (worktree real criada num temporário; sem o mock, a mesma chamada devolve o brief; com `subprocess.run` trocado por um que falha, sobe `AssertionError`, o que mostra o git no caminho).
Caminho de ataque: não é adversário, é a dúvida virando lista parcial: git recusando o repositório (dono diferente, `safe.directory`), filtro ilegível (`git` devolve 128 sem rodar) ou prazo. O H1b tiraria os briefs em voo dos prontos com a lista vazia e o Jarvis os dispararia de novo, o disparo dobrado que o desenho bloqueia.
Severidade: média (integridade do controle; sem dado nem segredo). Correção mínima, uma das duas: (a) em `ler_disparados`, devolver None quando a raiz não é clone do Forge (`e_clone_do_forge`), até o H1b decidir os projetos; ou (b) achar a cópia principal do projeto só pelo disco (`diretorio_comum(raiz)`, o `.git` comum, a pasta acima dele), com None quando não há diretório comum. Em qualquer uma, um teste T12 com raiz de projeto (worktree, `subprocess.run` e `socket.socket` recusando) que espera None ou a lista da cópia principal, nunca `[]`. Esforço P. Dono: tech-lead (autor do E1.1562).

Fora de achado, para o H1b: os caminhos que saem de `fechados` e do reselo em `em_voo` vêm de `selados` (do chamador) sem passar por `BRIEF_GRAVAVEL`; como a saída irá ao modelo no H2, o H1b deve entregar `selados` já na forma gravada ou filtrar aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 4d4aacc2 verde (suíte 1-10, bateria, catraca, instalação, teto de pulados, árvore já provada); só `bateria (espera parecer)` aguarda este parecer.
- ci: 4d4aacc27500925a10f072bf95f709bab58eaa93 verde

Ferramentas: leitura estática do diff e das funções do hook que ele chama, `tests.test_forge_disparados` local no 4d4aacc2 (17 testes OK) e a sonda S1. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
