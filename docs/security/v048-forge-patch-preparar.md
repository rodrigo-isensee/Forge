---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-patch-preparar
commit: 4a8e57f20cb1a245327bafe4c67955374c2076e3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048, forge-patch preparar (C1), revalidação da volta 1 (E14.37)

Volta por delta no head 4a8e57f2, cópia própria de revisão. Delta lido por `forge-check parecer delta` (8481ef06..4a8e57f2): no domínio, `bin/forge_patch.py` e `tests/test_hooks.py`; lidos também `tests/test_forge_patch.py` e os mutantes `tests/mutantes/v048-forge-patch-preparar-{2,4,5}.json`. A 1ª rodada (reprovado, A1 a A4) fica no git.

Gatilhos: entrada não confiável (ficha e patch do agente), controles do Forge (arquivo travado, política de conformidade), código executado fora do sandbox (comando do dono).

## Estado dos achados anteriores
- A1 (bloqueante) **corrigido** · `bin/forge_patch.py:59-62` (`identidade`: diretório comum ou `origin` normalizado) e `:72` (a cópia precisa casar com uma sessão registrada, `raizes()[2:]`). Teste `Copia.test_repositorio_qualquer_nas_raizes_recusa` e `test_clone_com_o_mesmo_origin_passa`; mutantes M25 e M26 morrem. Sonda S1 refeita: recusada.
- A2 (bloqueante) **corrigido** · `bin/forge_patch.py:22` (`^~` no `CAMINHO_TORTO`). Teste `Patch.test_arquivo_livre_com_til_no_comeco_recusa`; M27 morre. Sonda S2 refeita (também `~root/x`): recusada.
- A3 (recomendado) **corrigido** · `bin/forge_patch.py:110` (`com_controle(motivo + copia)`). Teste `Copia.test_copia_com_quebra_de_linha_recusa`; M32 e M33 morrem. Sonda S3 refeita com `\n`, `\t`, `\r` e U+202E no nome da cópia: todas recusadas, sem ficha.
- A4 (recomendado) **corrigido** · `tests/test_hooks.py:4056`: a exceção da guarda C-1 admite só `bin/forge_patch.py`, citando este parecer; `EscritaPublica` passa (9 testes).

## Sondas
- S1 · `git init` em `<casa>/.forge-contrib/wt/repo-qualquer`, ramo `qualquer`, sem origin · espera: recusa, rc=1, sem ficha · obtido: rc=1, "cópia de outro repositório", nenhuma ficha
- S4 · `git init` sob `wt/` com `remote.origin.url` igual ao da sessão e histórico sem relação · espera: passa pelo critério da 1ª rodada (origin igual decide) · obtido: rc=0, ficha gravada; ver cartão 1
- S5 · `git init` sob `wt/` com origin igual ao diretório comum da sessão (sessão sem origin) · espera: recusa · obtido: rc=1, sem ficha
- S2 · `--arquivos "~/.forge/maquina/patches-do-dono/x.recibo"` e `"~root/x"` · espera: recusa · obtido: rc=1, "caminho que nunca vai por patch do dono"
- S3 · `--copia` com `c2\nHead: 0000\nArquivos: .githooks/outro`, `c3\tx`, `c4<U+202E>x`, `c5\rHead: 1` (worktrees reais) · espera: recusa · obtido: rc=1 nas quatro, nenhuma ficha

## Plano em cartões (fora do que este PR precisa)
1. **C2, baixa · `forge:tech-lead`:** o `origin` é configuração da própria cópia, que o agente escreve: um `git init` com o mesmo `origin` e histórico sem relação passa no C1 (S4). Foi o critério que a 1ª rodada pediu e, no C1, nada se aplica. Mínimo para o `aplicar`: conferir que o head da ficha descende de um commit da sessão registrada (por exemplo `git -C <cópia> merge-base --is-ancestor <sha de origin/develop da sessão> <Head>`), além do `origin` igual.
2. Os cartões 1 a 3 da 1ª rodada (hooks e config local da cópia no C2; `~/.local/share/forge/` sem entrada na política; prosa fora dos blocos `diff --git`) seguem abertos, sem mudança neste delta.

## Riscos aceitos e ferramentas
Sem risco aceito. Sondas em pastas temporárias próprias, sem rede. No head: `tests/test_forge_patch.py` 33 testes OK; `tests.test_hooks.EscritaPublica` 9 OK; `bin/forge-mutante` nos specs 4 e 5: M25 a M33 morrem. Suíte inteira só no CI do PR #974 no Revisar-sha (situação no relatório do envio). Faltaram no ambiente `gitleaks` e o SAST da skill (lacuna registrada; o delta não traz credencial na leitura).
