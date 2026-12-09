---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido
commit: c0f408991c7f488cb036ca6ca2f4475c347b7ec9
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (E1.1145, PR 1357, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 1)

Base 9d7aca27, código no c0f40899 (o head da branch, aee1b74d, só soma o parecer do review). Cópia própria por `forge-copia clone ... --revisao`; um teste por vez, `FORGE_SUITE_PROCS=1`.

- ci: c0f408991c7f488cb036ca6ca2f4475c347b7ec9 verde (check-runs do commit: as 10 partes da suíte, bateria (passos, python 3.14, verificações longas, pareceres), instalação, teto de pulados, catraca e catraca (conferência) em success; só a bateria final espera parecer)

## Achados
- A1 (bloqueante) scripts/abrir-pedido-release.py:16 · `\d` sem re.ASCII: `--versao ٠.٤٩.٥` e `１.２.３` saem 0 e gravam release-<versão>.md fora da forma X.Y.Z (sonda abaixo). Use `[0-9]` em VERSAO e RELEASE e ponha o caso no subTest do ataque 3.
- A2 (recomendado) scripts/abrir-pedido-release.py:74 · o maior release-*.md ilegível (pasta homônima, link pendente, UTF-8 inválido) derruba com traceback e rc 1, o código de "já existe"; reproduzidos os três. Capture OSError e UnicodeDecodeError e saia 2.
- A3 (recomendado) scripts/abrir-pedido-release.py:16 · zeros à esquerda e tamanho livre passam: `0.049.5`, `00.49.05` e `0.49.` mais 40 noves gravam rc 0. Use `(0|[1-9][0-9]*)` com teto de dígitos, junto da correção do A1.
- A4 (recomendado) scripts/abrir-pedido-release.py:70 · na virada de minor o `Depende de:` herdado é o da versão anterior; diga no uso que --depende-de é obrigatório ali (igual ao A3 do review).

## Critério → teste → resultado
Sem especificação de UX; os critérios são os 5 ataques e os 8 testes do brief (E1.1140), cada um por subprocesso `-I` em fixture no TMPDIR.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque 1: grava o pedido com o corte da anterior | test_ataque_1_cria_o_pedido_com_o_corte_da_release_anterior | seis etapas, uma linha cada; sem a versão antiga | passou |
| Ataque 2: já existe, rc 1, nada tocado | test_ataque_2_segunda_rodada_sai_1_e_nao_toca_o_pedido | O_EXCL; bytes iguais | passou |
| Ataque 3: versão fora da forma, rc 2 | test_ataque_3_versao_fora_da_forma_sai_2_sem_gravar | vazio, `\n`, 4 partes, `/` | passou; não cobre dígito Unicode (A1) |
| Ataque 4: pasta link ou inexistente, rc 2 | test_ataque_4_pasta_link_ou_inexistente_sai_2_sem_gravar | link, inexistente | passou |
| Ataque 5: sem origem pede --depende-de | test_ataque_5_sem_origem_pede_depende_de | só release-*.md conta | passou |
| Origem sem `Depende de:` = sem origem | test_release_anterior_sem_depende_de_conta_como_sem_origem | n/a | passou |
| Maior versão pela ordem numérica | test_origem_e_a_maior_versao_pela_ordem_numerica | 10 > 9; nome inteiro | passou |
| `--depende-de` fora da forma de id | test_depende_de_fora_da_forma_sai_2_sem_gravar | quebra de linha, `..`, vazio | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho 9d7aca27a64869fac79a390d3ca22303dde2b19f --modulos test_abrir_pedido_release`, saída 0 de módulo):
```
vermelho: base=9d7aca27a648 head=aee1b74de561 módulos=test_abrir_pedido_release (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-release-abre-pedido.md, docs/indice-forge.md, docs/reviews/v049-release-abre-pedido.md, scripts/abrir-pedido-release.py
... os 8 testes: H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=8
```
Os 8 caem na base (script inexistente) e passam no head. Locais: test_abrir_pedido_release 8 OK, test_reval_delta 10 OK.

Mutação (`bin/forge-mutante --processos 1` nas duas specs, rev aee1b74de561): os 12 morreram, nas guardas das linhas 71, 72, 75, 84, 86 (duas), 88, 90, 92, 96, 114 e 115. `--cobertura --base 9d7aca27`: toda linha de guarda coberta; a linha 122 (ponto de entrada) isenta com motivo.

Sondas de QA (fixture com `release-0.49.4.md` em pasta do scratchpad, `python3 -I`; "nada gravado fora" confere a pasta pai):
- Passam a forma (rc 0, gravam): `٠.٤٩.٥`, `１.２.３` (A1); `0.049.5`, `00.49.05`, `0.49.` + 40 noves (A3).
- Recusadas rc 2, nada gravado: `0.49.5 `, ` 0.49.5`, `+0.49.5`, `-0.49.5`, `0.49.5` + U+2028; `--depende-de` com espaço final, `٠`, `é`, `a b`, `.hidden`, `..`, `a/b`, `\r`; `-x` (argparse, rc 2); sem argumentos; pasta que é arquivo.
- `--depende-de` com 5000 caracteres `x` passa e grava (id longo, sem teto; sem dano).
- Já existe: `--versao 0.49.4` rc 1; link pendente no alvo (com e sem --depende-de) rc 1, o destino do link não é criado, nada fora da pasta; só rc 1 para "já existe".
- Origem: `Depende de: v049 extra` conta como sem origem (rc 2); `\r\n` na linha lê `v049` e grava sem `\r`; `Depende de: ../x` na origem rc 2; pasta `release-0.50.0.md`, link pendente e bytes `ff fe` na origem: traceback, rc 1 (A2).
- Injeção de linhas: nenhuma entrada com `\n` ou `\r` chega ao texto (versão e id passam por fullmatch); o conteúdo gravado vem só do MODELO.
- Fora do escopo do script: não commita nem envia (sem git nem subprocesso no código).

Fora do brief, conferido: a entrada nova de CITACOES_CONHECIDAS é a contagem exata (1, a E2.5 do MODELO), não esconde citação real nem afrouxa regra; a linha do mapa de bin/forge-testes só acrescenta testes ao script novo.

## Parecer
Reprovado por A1: a guarda da forma X.Y.Z falha aberta com dígitos Unicode (severidade média, correção de uma linha; o relato fica neste parecer, porque o brief manda commitar só ele). Os demais achados são recomendados e viram cartão depois do merge, mas A3 cabe na mesma troca da expressão. Na volta, reteste só o delta (`forge-check parecer delta docs/qa/v049-release-abre-pedido.md`) e as guardas das linhas 16 e 18.
