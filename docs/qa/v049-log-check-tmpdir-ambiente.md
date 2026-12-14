---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-tmpdir-ambiente
commit: 175c16a7136fa583b1b728a2a1ce05329b5835ba
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (E1.2041, PR 1464, log-check sem TMPDIR)

1.ª rodada: diff inteiro c61cbc5a..175c16a7 (`tests/test_fechar_log_check.py`, `changelog.d/v049-log-check-tmpdir-ambiente.md`). O head remoto 1b910502 só soma o parecer de review. Sem especificação de UX nem contrato de API: a obrigação é a do cartão, o teste do caso "sem TMPDIR" não pode depender do /tmp do ambiente, que o sandbox não grava, e o `bin/forge-fechar` segue rodando sem a variável. Nenhum código de produção mudou.

- ci: 175c16a7136fa583b1b728a2a1ce05329b5835ba verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O `mktemp` do passo 1 não cai em /tmp: o falso põe TMPDIR só no processo dele e o script segue sem a variável | `FecharLogCheck.test_tmpdir_com_espaco_e_aspa_fica_entre_aspas_simples_e_sem_tmpdir_nao_leva_o_prefixo` (2.ª chamada) | ambiente com /tmp só de leitura | passou (cai na base dentro do sandbox) |
| A parada é a do check vermelho, não falha do ambiente (rc 1) | mesmo teste, `assertEqual(r.returncode, 1)` | rc de ambiente quebrado | passou |
| Sem TMPDIR a dica sai sem o prefixo `XDG_CACHE_HOME` | mesmo teste, `assertEqual(self.dicas(r), ["para ler: gh run view 12 --log-failed"])` | variável ausente | passou |
| Os demais 11 testes do módulo não regridem | `tests.test_fechar_log_check` inteiro | n/a | passou (12 testes OK) |

## Cenários e resultado real
- Vermelho antes do verde, feito à mão no sandbox (o `bin/forge-testes --vermelho` não prova aqui: ele roda com TMPDIR herdado e o mktemp do passo 1 nunca cai em /tmp). Saída do forge-testes: `vermelho: base=c61cbc5a90b0 head=1b9105024b48 módulos=test_fechar_log_check`, `contagem: não prova (passa na base)=12`, `nenhum teste prova a mudança`, registrada como está. À mão: o teste da base (`git show c61cbc5a9:tests/test_fechar_log_check.py`) no sandbox, sem TMPDIR e com /tmp em só leitura, falha com a lista de dicas vazia contra `['para ler: gh run view 12 --log-failed']` (`FAILED (failures=1)`); o teste do head, no mesmo sandbox, dá `Ran 1 test in 5.356s OK`. A causa fica provada: sem TMPDIR o `mktemp` cai em /tmp. Árvore restaurada com `git checkout` depois.
- Módulo no head, dentro do sandbox: 12 testes, todos `H=ok` na rodada do forge-testes.
- Guardas e mutantes: o diff não muda linha de guarda do código de produção (só um teste e o fragmento do changelog), então não há mutante a declarar. A mutação relevante é tirar o `mktemp` falso, que é a base: o teste cai.
- Bordas lidas: o `shutil.which("mktemp")` é avaliado antes de o falso ser escrito, com o PATH do processo de teste, então não recursa para o próprio falso; o `exec` do falso repassa `"$@"`, e os demais `mktemp` do script (log, `-d`) herdam a mesma saída. O A1 do review (aspas em `self.tmp` e `which` nulo) é recomendação dele e não bloqueia: `self.tmp` vem de `tempfile`, sem espaço.
- Janela de carga: não se aplica (sem E2E nem medida de velocidade).
- Suíte inteira: não rerrodada; vale o CI do head (PR), que está verde, fora `bateria (espera parecer)`.
