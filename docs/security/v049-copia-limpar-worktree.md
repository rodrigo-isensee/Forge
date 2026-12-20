---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-worktree
commit: ac4892b422032f72ef641bcc1a6cecfc4b91d4c5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049-copia-limpar-worktree (E1.2952, PR 1600, primeira rodada)

Esta é a primeira rodada, sobre o diff `dd93e13f..ac4892b4`: o corte 1 do WORKTREE-REMOVE-LIMPAR-E-FECHAR, em que o `forge-copia limpar` tira a worktree pelo descritor. Fecha, só no `limpar`, o cartão aberto no parecer de segurança do PR 1591 (`git worktree remove` seguia o link trocado no meio). O `forge-fechar` fica para o corte 2.

## Gatilhos
Gatilhos: controle do Forge que apaga pasta fora do sandbox (`forge-copia limpar`), ataque A13 (mitigação M13 de WORKTREE-REMOVE-SEGUE-LINK) estendida ao `limpar`.

## Lido
- **M13 no `limpar`.** O que mudou:
  - **Marca e saída sem git.** A marca (dispositivo e inode) é tirada antes da segunda conferência de sujeira (`bin/forge-copia:669`). O ramo da worktree já não chama `git worktree remove` nem `prune` (`:675-683`; `grep` no arquivo inteiro: nenhuma chamada sobra).
  - **Antes de mexer na pasta.** O `tirar_worktree` (`:695-726`) reaproveita `administracao`, que confere a ida e a volta do gitdir e abre sem seguir link (`:701`). Também reaproveita `abrir_pasta`, com a pasta e o `.lixo` abertos com O_NOFOLLOW (`:706`), e segura a worktree travada (`:704`).
  - **Troca de nome e conferência.** A troca de nome vai pelos fds (`:712`), e a pasta movida é comparada com a marca (`:714`). A trocada volta ao nome ou fica como `fica-*`, que o `terminar_lixo` nunca apaga (`:715-720`).
  - **Remoção.** O `rmtree` vai por fd (`:721`), e a administração sai por último, pelo fd (`:725`).

  Os testes de `tests/test_forge_copia_limpar_worktree.py` provam a mitigação:
  - o link trocado entre a conferência e a remoção volta ao nome e deixa a sentinela intacta;
  - o link trocado no meio do `rmtree` também deixa a sentinela intacta;
  - a administração falsa, a worktree travada e o `.lixo` que é link fazem a worktree ficar;
  - nenhum argv tem `worktree remove` nem `prune`.

  A spec `tests/mutantes/v049-copia-limpar-worktree.json` cobre cada guarda de `:669-721`.
- **Sondas próprias (scratchpad, fora do repo).** Fiz a troca antes da marca, durante a consulta ao gh:
  - a worktree trocada por link para uma pasta de fora sai em recusa rc 2, porque a sujeira lê o alvo e a sentinela fica intacta;
  - a worktree trocada por link para outra worktree limpa sai com rc 1, porque a `administracao` não aponta para ela, e a outra fica.

  As duas guardas valem mesmo quando a marca é tirada já do objeto trocado.
- **Comum lido da cópia.** O `<comum>` vem do `rev-parse` da própria cópia (`:700`). Para fazer o `tirar_administracao` apagar algo, o agente da cópia teria de gravar o `gitdir` de volta dentro desse `<comum>`, numa pasta em que ele já escreve. Ele não ganha nada que já não tenha. O `git worktree remove` de antes confiava no mesmo `.git`.
- **Sem releitura depois da troca de nome.** O `limpar` não relê a pasta depois da troca de nome, ao contrário do `remover` do varrer (A5). A janela vai da segunda conferência (`:672`) ao `rename` (`:712`) e é da mesma ordem que a janela do `git worktree remove` que saiu, entre o status dele e a remoção. Não há atacante que ganhe com ela. Fica registrada como observação de robustez, sem achado.
- **Fora do brief:**
  - `bin/forge-testes` (`:183` e `:242`): só acrescenta `test_forge_copia_limpar_worktree` à tupla `FORGE_CHECK` e ao mapa de `bin/forge-copia`. Nada sai.
  - `tests/test_testes_tocados.py:93-94`: acrescenta o mesmo módulo à lista esperada.
  - `tests/mutantes/v0479-limpeza-fim-item-2.json`: os dois mutantes realinhados continuam mirando a mesma guarda, o ramo da worktree (`:675`) e o motivo para ela ficar (`:681`), e os mesmos testes.

Afrouxamento real: não. A remoção ficou mais estrita que o `git worktree remove`. O registro e o mapa só crescem. Os dois mutantes realinhados mantêm a guarda e o teste, e a mutação das duas specs passou no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do ac4892b4 (run 50505481999, `headSha` igual, `completed success`) verde: suíte 1 a 10, as baterias de passos, pareceres, python 3.14, verificações longas e suíte verde à espera de parecer, a instalação, a mutação das duas specs do diff e o teto de pulados. O vermelho é só a `catraca`, que espera os pareceres e o rótulo.
- ci: ac4892b422032f72ef641bcc1a6cecfc4b91d4c5 verde

Ferramentas: leitura estática do diff. No ac4892b4, rodei `tests.test_forge_copia` (170 testes, OK) e `tests.test_forge_copia_limpar_worktree` (8 testes, OK), além das duas sondas acima. Não rodei varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
