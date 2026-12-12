---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-laco-supervisor
commit: 519becb3e2574b64c1a08980e5cfeff1f1d04d93
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (PR 1416, laço supervisor do atalho `jarvis`, BP3 S1)

Etapa E1.1635. Diff lido: `8f45ded7..519becb3` (`scripts/jarvis`, `tests/test_sessao_automatica.py`, `README.md`, fragmento). Os commits depois do código (`eff3223e`, `59e35c1c`) só trazem os pareceres de QA e de review.

- ci: 519becb3e2574b64c1a08980e5cfeff1f1d04d93 verde

## Gatilhos
Gatilhos: atalho que reabre a sessão em modo automático sem ninguém olhando (proposta `docs/propostas/v0479-bp3-sessao-duravel.md`, seção 8); nenhum item da lista da R-SEGURANCA (sem `hooks/`, `.github/`, segredo nem dependência).

## Resumo
O laço (`scripts/jarvis:113-140`) só roda com `TMUX` definido e sem `--sem-tmux`; fora disso é o `exec claude` de antes. Reabre só em código 128 ou mais, fora 129 e 130 (lista positiva, AR-3), com o mesmo vetor `args` montado uma vez (`scripts/jarvis:49`, `:123`), sem `eval` e sem montar texto de comando. Teto de 3 reaberturas na janela de 1800 s, contado direito; o registro só escreve data, projeto saneado, código e tentativa. Nada que hoje fecha a sessão passa a reabrir. Os cinco ataques do brief não são exploráveis (sondas abaixo, em pasta temporária, com `claude` e `date` falsos no PATH).

1. **Laço sem fim ou rajada:** `FORGE_JARVIS_ESPERA_TESTE=0` tira só a pausa, não o teto: 4 aberturas (1 + 3) e `tentativa=teto`, rc=137, em 1 s. Vazio, `-1`, `abc` e `1e9` voltam aos 10 s (`scripts/jarvis:116`): 4 aberturas em 30 s. Com relógio falso: passo de 500 s para no teto; passos de 600 s e 1000 s seguem reabrindo (a 4ª queda já está fora dos 1800 s, `-lt` estrito), o que é o desenho (3 por 30 min). Relógio que volta mantém as entradas (diferença negativa < 1800): falha para o lado seguro. A variável é do próprio usuário; quem a muda já roda código como ele.
2. **Argumentos:** projetos `a b; touch PWNED`, `$(touch PWNED2)`, `` `touch PWNED3` ``, `-p`, `--continue` e com quebra de linha: o `--remote-control` recebe um único argumento `Jarvis - <nome>`, igual nas duas aberturas (registro com `%q`); nenhum arquivo `PWNED*` criado.
3. **quedas.log:** `\n`, `\r`, `\t`, `\v`, `\f` e espaço viram `_` (`scripts/jarvis:119`): um nome com `\nprojeto=forjado codigo=0 tentativa=9` dá 1 linha só. Permissão segue o umask (022: pasta 755, arquivo 644; 077: 700 e 600); o conteúdo não é sensível (nome da pasta e código). Link simbólico no lugar do `quedas.log` é seguido pelo `>>`, mas plantá-lo exige escrever no `$HOME` ou no `XDG_STATE_HOME` do usuário, e o que se anexa é a linha fixa: sem ganho. A saída do `claude` falso (`SAIDA-DO-CLAUDE`) nunca chega ao arquivo (também no teste `test_queda_repetida_para_no_teto_e_avisa`).
4. **Reabertura sem `--continue` ou com outro modo:** o vetor é o mesmo da primeira abertura (`--continue --permission-mode auto --remote-control ... --settings ...`), conferido byte a byte nas duas aberturas da sonda 2 e no teste `test_morte_por_sinal_reabre_com_continue_e_registra_a_queda`. Não há sinalização nova de permissão.
5. **Fechar de propósito:** `claude` morto por SIGHUP sai 129 e por SIGINT 130: 1 abertura, sem registro. Sinal ao grupo inteiro (o `tmux kill-session`, o Ctrl+C no terminal) com `os.killpg`: SIGHUP, SIGINT e SIGTERM durante o `claude` matam o atalho junto, 1 abertura e 0 quedas; SIGINT e SIGHUP durante a pausa de 10 s: 1 abertura, sem reabrir. Só reabre o `claude` que morre sozinho (SIGTERM, SIGKILL, SIGSEGV dirigidos a ele: 2 aberturas), que é a queda que o D1 do dono pede. Nenhum código do Forge mata o `claude` de propósito (`git grep` de `pkill`/`kill`/`os.kill` em `bin/`, `hooks/`, `scripts/`, `templates/`: só grupos próprios de suíte, mutante e pre-push).

Lacuna de teste que o QA já registrou, agora coberta por sonda: o ramo sem `tmux` no PATH (`TMUX` vazio, PATH sem `tmux`): `exec claude`, 1 abertura, rc=137, sem `quedas.log`; e a janela de 30 min vencendo (relógio falso acima).

## Detalhe dos achados
Recomendação sem achado (não explorável, fica em prosa): o saneamento de `scripts/jarvis:119` troca só a classe espaço; o ESC (0x1b) de um nome de pasta chega cru ao `quedas.log` (sonda: `esc\e[2Jx` gravado como `033 [ 2 J`). Não forja linha; só muda a tela de quem fizer `cat` do arquivo. Caminho de ataque: nenhum realista, porque o nome é de uma pasta no `$HOME` que o próprio usuário abriu, e o mesmo nome já vai ao `tmux` e ao `--remote-control`. Correção opcional: `${projeto//[[:space:][:cntrl:]]/_}`. Severidade informativa, esforço P, dono `devops-engineer`; vai às ideias pelo Jarvis.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados: `python3 -m unittest tests.test_sessao_automatica.AtalhoReabreNaQueda` (5 testes, OK); `shellcheck scripts/jarvis` rc=0; as sondas acima com harness em pasta temporária. Ausentes no ambiente (lacuna, sem instalar): `gitleaks`, `semgrep`, `zizmor`, `actionlint`, `osv-scanner`; o diff não traz segredo, dependência nem workflow.
