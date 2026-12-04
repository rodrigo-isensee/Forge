---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-caminho-real
commit: 101f5f700028c8477426fc603b619ac599f29468
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1168, forge-copia no caminho pedido e limpar do clone em --detach)

1.ª rodada no head 101f5f70 (E1.112). Diff lido: `origin/develop...101f5f70` (bin/forge-copia, tests/test_forge_copia.py, as duas specs de mutantes do item, M7 da v0479-limpeza-fim-item e o fragmento changelog.d).

**Afrouxa: não.** Gatilhos: script que apaga pasta (`shutil.rmtree` em bin/forge-copia:358), caminho com link simbólico, guarda de limpeza (LIMPEZA-AO-FIM-DO-ITEM).

## O que está provado
- Clone alheio de outro origin fica: bin/forge-copia:322 compara o origin da pasta de onde roda com o da cópia (`test_clone_em_detach_de_outro_repositorio_fica`, M3 morto).
- Worktree em --detach fica (bin/forge-copia:319; `test_worktree_em_detach_fica`, M2).
- HEAD fora da base fica (bin/forge-copia:324; `test_head_solto_fica`, M4). A troca do valor esperado desse teste (antes: todo HEAD solto ficava; agora: HEAD solto fora da base fica) é a mudança pedida pelo cartão e não afrouxa: o caso antigo (solto na base, limpo e na origem) passou a ser o caso apagado de propósito, coberto por `test_clone_em_detach_do_fechamento_e_apagado_sem_ler_o_gh` (M5, M6); M7 da v0479 foi realinhado para a linha nova e segue com o mesmo teste.
- Commit local no HEAD solto ainda apontado pelo HEAD fica (`rev-list --all` inclui o HEAD, bin/forge-copia:303; sonda local com `--base HEAD`: recusado, "commit fora da origem").
- O PR mesclado não vale para o clone em --detach (bin/forge-copia:307; M1).
- Link simbólico no caminho: o limpar resolve o destino (bin/forge-copia:331) e confere `commonpath` com a pasta liberada; um link dentro de `wt/` para um clone fora dela é recusado (sonda local: rc=2, a pasta de fora fica). O clone grava no caminho pedido (bin/forge-copia:418) depois de `destino_dentro` conferir o caminho real; a janela entre a conferência e o clone só é alcançável pelo próprio usuário local (sem ganho), não é achado. `shutil.rmtree` recebe o caminho já resolvido.
- Mutantes das duas specs do item: 9 de 9 mortos nesta máquina (carga abaixo de 8, um processo).

## Achados
- A1 (bloqueante) bin/forge-copia:303 · clone em --detach com commit local não enviado que só o reflog guarda (commit no HEAD solto e `switch --detach origin/base` depois) é apagado: `rev-list --all` não lê o reflog; o cartão E1.98 pede não apagar clone com trabalho não enviado (S1)

## Sondas
- S1 · clone `--d2`; commit vazio no HEAD solto; `git switch -q --detach origin/base`; `forge-copia limpar <clone> --base origin/base` · espera: rc=2, o clone fica (commit local não enviado) · obtido: rc=0, "apaguei a cópia ... em --detach", o commit perdido

## Detalhe dos achados
A1. Evidência: bin/forge-copia:303 (`rev-list --all --not --remotes`) e bin/forge-copia:324 (só o HEAD atual é conferido contra a base). Caminho: não há atacante; quem perde é o próprio agente ou o dono, quando o clone do fechamento (ou um `--d2` usado para um ajuste) recebe um commit no HEAD solto e depois volta à base; o git avisa que o commit ficou para trás, ele vive só no reflog, e o limpar novo apaga a pasta com ele. Antes deste PR o HEAD solto nunca era apagado, então o caminho nasce no delta. Severidade: baixa (perda de trabalho local, sem vazamento), bloqueante por requisito do cartão. Correção mínima: no ramo `solto`, contar também o reflog na conferência de commit fora da origem (`rev-list --all --reflog --not --remotes`, só para o clone em --detach, para não mudar o clone de branch) e um teste com o roteiro da S1 que falha antes. Esforço: P. Dono: tech-lead (autor do E1.98).

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: 101f5f700028c8477426fc603b619ac599f29468 verde

O CI do head (run 47261742503 e catraca 47261742513) está todo verde: baterias, instalação de ponta a ponta python 3.14, suíte 1 a 10, teto de pulados, catraca e conferência; só `bateria (espera parecer)` espera os pareceres. Nesta máquina rodaram só a classe `tests.test_forge_copia.Limpar` (34 testes, OK), as sondas locais em pasta temporária e o forge-mutante das duas specs do item. Ferramentas: leitura do diff, git e o interpretador local; nenhuma ferramenta de varredura foi preciso.
