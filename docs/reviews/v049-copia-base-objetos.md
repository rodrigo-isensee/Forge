---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 1f75458474f3e49727858ac4cd7406f4f93db708
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, forge-copia base --atualizar e --desligar (PR #1487, corte C1 do COPIA-LEVE-DISCO, E1.2141; review E1.2150)

Esta é a 1.ª rodada. O autor é outra instância do `tech-lead`, e este review é um portão independente. O diff vai de `ac9fee9e` (Base-sha) até `1f754584` e tem 5 commits.

- ci: 1f75458474f3e49727858ac4cd7406f4f93db708 verde

`gh pr checks 1487` no head `1f754584`: passaram as 10 partes da suíte, `instalação (python 3.14)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (passos)`, `bateria (pareceres)`, `bateria (suíte verde, falta parecer)`, `teto de pulados`, `árvore já provada na develop`, `catraca` e `catraca (conferência)`. Só `bateria (espera parecer)` está pendente, à espera dos pareceres.

## O que foi conferido
1. **Escopo.** O diff faz o que pede a linha C1 do desenho `copia-leve-disco.md` e não vai além dela: o modo `base`, com `--atualizar` e `--desligar`, a base nua em `${XDG_STATE_HOME:-~/.local/state}/forge/objetos/<id>.git` e o `<id>` de 16 hex do sha256 do `url_normal`. A base nasce por `clone --bare --reference-if-able <comum> --dissociate` num `.novo`, que só vira a base pelo rename. Leva `gc.auto 0` e `maintenance.auto false` e faz fetch `+refs/heads/*`, sem prune. O clone das cópias e os atalhos ficam para o C2 a C4, como o PR diz.
2. **Ataques C1 do desenho, um teste por linha.** Cobertos:
   - recusa no sandbox (`SANDBOX_RUNTIME`, presente no ambiente do sandbox);
   - estado dentro do `allowWrite`, com o caminho real e o relativo a partir do repositório;
   - URL fora da lista positiva, com 10 formas e o `core.sshCommand` plantado sem rodar;
   - base de outro origin;
   - link em `objetos/`, na base e no `.novo`, nos dois modos e sem tocar o alvo;
   - trava ocupada;
   - `.novo` interrompido;
   - clone ou fetch com falha ou teto.

   O remoto é falso e local (AR-4), e o ambiente é limpo.
3. **Guardas e mutantes.** O `forge-mutante --cobertura --base ac9fee9e` não deixa lacuna: as 14 linhas de condição do diff estão em `tests/mutantes/v049-copia-leve-1.json`, `-2.json` e `-3.json` (19 mutantes). Rodei as três specs com `--processos 1` (a máquina tinha folga) e os 19 morreram. Três deles morrem por erro do teste, mas o erro é o próprio efeito do mutante:
   - o `isinstance` tirado em `bin/forge-copia:782` dá `TypeError`;
   - o `lexists` trocado em `:833` faz o rename sobre uma base cheia;
   - no `islink` de `:811`, a 1.ª subTest cai por asserção.

   O ajuste da guarda do destino (`bin/forge-copia:876`) em `v049-copia-varrer-seco-2.json` acompanha a linha mudada (AR-12).
4. **Testes do item.** `python3 -m unittest tests.test_forge_copia_base` passou nos 15 testes. O mapa de `bin/forge-testes` e o de `tests/test_testes_tocados.py` levam o módulo novo.
5. **Leitura.**
   - O git da base roda com `env -i`, `AMBIENTE`, `BLINDADO`, só `https` e teto de 600 s. O teto vira rc 124, e o `.novo` sai na falha.
   - A trava usa `O_NOFOLLOW` e `flock` não bloqueante.
   - A ordem das recusas (sandbox, URL, estado, link, trava) não deixa nada escrito antes de recusar.
   - Os nomes são claros, as funções são curtas e a docstring do módulo traz o contrato (COPIA-BASE-OBJETOS).
6. **Tamanho, commits e regras.**
   - O diff tem cerca de 100 linhas de código (`bin/forge-copia` e uma linha do mapa), com um comportamento só (H1).
   - Os commits seguem Conventional Commits em português.
   - O fragmento está em `changelog.d/`.
   - `R-CUSTO`: nada vai à rede nos testes.
   - `R-NEUTRO`: o diff não traz nada de projeto.

## Achados
- A1 (recomendado) bin/forge-copia:788 · HOME e GIT_CONFIG_GLOBAL em /dev/null tiram o ajudante de credencial: com origin privado, o clone e o fetch da base sempre falham e só avisam (o PR já o diz). Nos projetos (C4), quase sempre privados, não haverá base; decidir a credencial antes do código do C4.
- A2 (recomendado) bin/forge-copia:781 · livres_no_sandbox lê só o .claude/settings.json do Forge e do repositório, mas o allowWrite do sandbox também soma o settings.local.json do repositório e o settings.json do usuário. Incluir esses escopos fecha a 2.ª barreira; o desenho só pedia os dois arquivos.

## Parecer
**Aprovado** no head `1f75458474f3e49727858ac4cd7406f4f93db708`.
- O código faz o corte C1, com os seis ataques do desenho em teste.
- A cobertura de mutantes não tem lacuna, e os 19 morreram.
- O CI do head está verde.

A1 e A2 são recomendados e viram cartão depois do merge.
- **A1:** o C4 depende dele para ter ganho nos projetos.
- **A2:** o problema é de defesa em profundidade. A barreira principal é o próprio sandbox, que não deixa o agente escrever em `~/.local/state`.
