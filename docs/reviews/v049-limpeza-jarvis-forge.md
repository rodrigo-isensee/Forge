---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: 119ed2be131ec4fb6765901cc8aafe29d9a1e8d0
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1006, PR 1329, cartão LIMPEZA-CLONES-VELHOS, PR-9)

Revisado: o commit 119ed2be sobre a base cb5bf17b (`scripts/jarvis-forge`, `bin/forge-testes`, `tests/test_jarvis_forge_limpeza.py`, duas specs de mutante e o fragmento do changelog).

- ci: 119ed2be131ec4fb6765901cc8aafe29d9a1e8d0 verde
- testes afetados (1 processo): `python3 -m unittest tests.test_jarvis_forge_limpeza` deu 11 testes OK.
- mutantes: `bin/forge-mutante --processos 1`, uma spec por chamada. Os 10 mutantes declarados morreram: 8 em `tests/mutantes/v049-limpeza-9.json` e 2 em `tests/mutantes/v049-limpeza-9-2.json`. `--cobertura --base cb5bf17b`: as guardas das linhas 45, 52, 55, 122, 126, 132, 137, 139, 145 e 371 estão cobertas. As linhas 21 e 27 têm só texto, sem mutante.
- tamanho (H1): cerca de 52 linhas de código, abaixo do teto.

## Achados
- A1 (bloqueante) scripts/jarvis-forge:351 · A reentrada no tmux só repassa FORGE_ABERTURA_FEITA pelo `env`. Com um servidor tmux já no ar, a sessão nova usa o ambiente global do tmux, e FORGE_LIMPEZA=0 e FORGE_LIMPEZA_TETO se perdem: a limpeza apaga contra o opt-out. Repasse os dois no `env` e faça teste com tmux falso de ambiente limpo.
- A2 (recomendado) tests/test_jarvis_forge_limpeza.py:35 · O tmux falso herda o ambiente inteiro do cliente (`exec bash -c`), mais frouxo que o real. Foi por isso que o A1 passou verde. Ele deve repassar só o que vem pelo `env` do comando (checklist 12).
- A3 (recomendado) scripts/jarvis-forge:126 · O desenho (limpeza-clones-velhos.md, linha 26) pede `python3 -I`, e o script roda a ferramenta pelo shebang (`env python3`), sem isolar PYTHONPATH nem o site do usuário. Use `timeout ... python3 -I "$ferramenta" varrer --apagar`.

## Sondas

## Parecer
Reprovado por causa do A1. O caminho padrão (sem `--sem-tmux`, fora do tmux) termina em `exec tmux new-session` (linha 351). O processo que abre o claude e roda `limpar_ao_fechar` é o da reentrada, e o ambiente dele vem do tmux, não do terminal do dono. Pelo tmux(1), uma sessão nova recebe o ambiente global do servidor mais as variáveis de `update-environment`, e FORGE_* não está nessa lista. Quando outro servidor tmux já está no ar, `FORGE_LIMPEZA=0 jarvis-forge` passa na validação externa (linhas 49 a 56), mas a reentrada lê o padrão 1 e roda `varrer --apagar`. Isso descumpre o requisito "FORGE_LIMPEZA=0 desliga" e é o gatilho de segurança do brief (remoção de pasta fora do sandbox). O teto também volta a 300 s. O próprio script já passa FORGE_ABERTURA_FEITA pelo `env` pelo mesmo motivo. Não rodei a sonda com tmux real: o sandbox recusa o socket do tmux ("Operation not permitted"). A prova está na leitura e na semântica documentada do tmux, e o teste não pegou o defeito por causa do falso frouxo (A2).

Correção sugerida, no autor: na linha 351, `env FORGE_ABERTURA_FEITA=1 FORGE_LIMPEZA="$limpeza" FORGE_LIMPEZA_TETO="$teto_limpeza" "$eu" ...`. Os dois valores já foram validados antes. Junto, um teste com tmux falso que roda o comando sob `env -i` (só PATH e HOME) e confere que FORGE_LIMPEZA=0 não chama a ferramenta, e um mutante nessa linha.

Conferido sem achado:
- `--limpar` roda a ferramenta da vigente a partir do ~/Forge e sai com o rc dela (`|| rc=$?`, AR-6).
- O `exec claude` saiu: o rc do claude é preservado e a limpeza roda uma vez, com `timeout` sobre o grupo de processos e a saída num arquivo (`limpeza-ao-fechar.log` em XDG_STATE_HOME).
- A falha e o teto viram aviso de uma linha e nunca o código da sessão.
- A validação de FORGE_LIMPEZA (0 ou 1) e de FORGE_LIMPEZA_TETO (1 a 300, regex e faixa) sai com rc 2 antes de abrir o claude.
- Com a vigente sem `"varrer"`, o script avisa e nunca usa a ferramenta do ~/Forge.
- `--limpar` com `--dev` ou com `--atualizar-vigente` sai com rc 2.
- A ajuda vai até a linha 16.

Conflito: o merge com o PR 1325 (`melhoria/v049-testes-corte-barato`) sai limpo (`git merge-tree`). O merge com o PR 1327 (`melhoria/v049-copia-worktree-msg`) conflita numa linha de `bin/forge-testes`, a entrada `bin/forge-copia` do MAPA. Os dois acrescentam um módulo à mesma tupla. A resolução é a união (`test_forge_copia_worktree_msg` e `test_jarvis_forge_limpeza`) com os dois comentários. Quem entra depois resolve, e o `forge-check pr` aponta quem revalida.

Ordem do merge: a `main` está na 0.49.2 (tag v0.49.2), e a 0.49.3 ainda não chegou. Pelo pedido (E1.1002), o PR fica em rascunho até a PR-5 e a 0.49.3 estarem na main.
