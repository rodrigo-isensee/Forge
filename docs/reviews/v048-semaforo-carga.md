---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-carga
commit: 13ab9840e1f353c3b9c465a58b8e449f8c4f7b49
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (O7 PR2, admissão do hook pesado pela carga)

1.ª rodada, E14.323, PR #1005 no head 13ab9840, Base-sha 1bc33680. O afrouxamento de R-TETO é ordem do dono (28/11 21:44, item 7) e não está em revisão.

## Escopo lido
- `hooks/pesado.py` (+31 -12): `tem_folga` substitui `maquina_cheia` nos dois pontos de admissão e no `motivo`; `livre` ganha `piso`; `intervalo_s` com `INTERVALO_S = 15`. `ESPERA_S = 240` não muda. Cerca de 30 linhas de código, abaixo do teto H1.
- `tests/test_maquina.py`, as specs `tests/mutantes/v048-semaforo-carga.json` (nova), `v048-semaforo-livre.json` e `v0476-mp2-mp4-2/-3/-6.json` realinhadas, e `changelog.d/v048-semaforo-carga.md`.
- O merge c564f2db trouxe a develop com o conflito em `hooks/pesado.py` resolvido. O fragmento `v048-semaforo-livre.md` saiu porque a release 0.48.1 já o consumiu (#994; a entrada de `livre()` está em `CHANGELOG.md:16`). O diff contra a Base-sha não tem outro fragmento apagado.

## Checklist (regras de leitura)
- Desenho: faz o que o PR2 pede. Com vez viva de outro projeto, a admissão passa por `livre` (carga por núcleo e memória com o `piso_memoria_gb` do projeto) e espera 15 s depois da última admissão. Sem vez viva, admite sem medir. O A2 do PR1 (piso configurado) fica resolvido pelo `piso=agentes.piso_de_memoria(hook.config())`.
- Isenção da guarda apagada (`len(outras_vezes(...)) >= vagas()`): o motivo está na spec, e M1 (carga, não vaga), M5 e M6 provam a troca. Aceita.
- Testes: os quatro novos têm `/proc` simulado (`FORGE_PROC`, `FORGE_NPROC`) e intervalo 0 no `setUp`, sem depender da carga da máquina. Os antigos que pressupunham vagas fixas passaram a fixar a carga alta.
- Documentação: o texto do hook não acompanhou a mudança (A1).
- Commits: Conventional Commits em português, com a etapa citada.

## Verificação
- `python3 -m unittest tests.test_maquina tests.test_pesado_livre` (ambiente limpo): 47 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-semaforo-carga.json` (rev 13ab9840e1f3, spec 114fa32d): M1, M2 e M3 morreram em :206/:203, M5 em :200, M6 em :439.
- `bin/forge-mutante tests/mutantes/v048-semaforo-livre.json`: M2 a M8 morreram (:177 a :180).
- `bin/forge-mutante --ids P8,P9,N15` nas specs v0476-mp2-mp4-3/-6: morreram em :439, :483 e :451.
- `bin/forge-mutante --cobertura --base 1bc33680`: todas as linhas aparecem como "coberta" ou "isenta", nenhuma como "sem mutante". `--conferir`: os trechos das specs estão no lugar.
- Segurança (E14.325, parecer em 2c9870d7) reprovou por A1: KeyError em `tem_folga` quando há duas leituras de `pesado.json` e `motivo` é chamado fora da trava. Cito o achado sem refazê-lo. É defeito de lógica do autor e volta junto com o A1 abaixo.
- ci: 13ab9840e1f353c3b9c465a58b8e449f8c4f7b49 verde

## Achados
- A1 (bloqueante) docs/hooks.md:101 · o texto do hook ainda diz "no máximo 1 tarefa pesada por 6 núcleos ao mesmo tempo", e este PR troca essa regra pela admissão por livre() com 15 s entre admissões. A doc afetada vai na mesma entrega (definição de pronto, AR-9). As branches teto e vigia também não corrigem.
- A2 (recomendado) bin/forge-status:150 · mostra "tarefas pesadas N de vagas()", mas vagas() já não limita a admissão: com carga baixa aparece "3 de 2". Trocar o rótulo ou tirar o total (cartão para o PR3/PR4, como já anotado no pedido).
- A3 (recomendado) hooks/pesado.py:191 · FORGE_PESADO_INTERVALO_S, que é para os testes, também zera o intervalo em produção. Segue o precedente de FORGE_PROC e FORGE_NPROC, mas cabe um cartão para restringir as variáveis de teste ao ambiente de teste.

## Sondas

## Parecer
Reprovado. A troca de `vagas()` por `livre()` faz o que o desenho pede, os mutantes declarados morrem, a isenção tem motivo e o CI do head está verde. Bloqueia só o A1: `docs/hooks.md:101` descreve a regra antiga, e a correção é uma frase. A volta também precisa resolver o A1 da segurança (KeyError em `tem_folga`). A2 e A3 não devolvem a entrega e viram cartões.
