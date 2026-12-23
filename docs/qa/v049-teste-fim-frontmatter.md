---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-fim-frontmatter
commit: dc13ec0bfbe2afa819221b2525f9481ee33048d3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 (teste do fim do frontmatter, E1.3377, PR 1660)

Quem assina não escreveu o teste. O diff contra a base `11c379027921fa8bb91daaf76248e8dc2b26c26b` só soma linhas: um teste, a spec de mutação e o fragmento de changelog. Nenhuma linha de produção, hook, portão ou invariante muda, logo não há afrouxamento.

- ci: dc13ec0bfbe2afa819221b2525f9481ee33048d3 verde

Leitura de `gh pr checks 1660`: 23 aprovados, 5 pulados (jobs de push na develop e cobertura) e 1 pendente, `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3373: o `commit:` escrito no corpo, depois do frontmatter, não é buscado | `test_commit_no_corpo_depois_do_frontmatter_nao_e_buscado` | segundo `---` do frontmatter | passou |

## Cenários e resultado real

**Falha sem a parada (prova no CI).** Job `mutação (specs do diff)` do head (check-run 157786917194), sobre o merge de `dc13ec0bf` em `11c379027`. O único mutante de `tests/mutantes/v049-teste-fim-frontmatter.json` tira a parada no segundo `---` em `bin/forge-fechar:881` (`commits_dos_pareceres`) e morreu, sem a marca de erro.

```
base=11c379027921fa8bb91daaf76248e8dc2b26c26b mb=11c379027921fa8bb91daaf76248e8dc2b26c26b rev=d871eba3b67570dbe1423ac3eed36a5d0fd97e00
forge-mutante: pedido=v049-teste-fim-frontmatter rev=d871eba3b675 spec=4b1f0a3b0859c1b6927b9de5b3637119e7949fe24818459b615e922229ba181c
morreu · bin/forge-fechar:881
```

(Na terceira linha, o ID curto do mutante foi omitido.)

**Local.** `python3 -m unittest tests.test_fechar_pareceres_release` sob `env -i` (só `PATH`, `HOME`, `TMPDIR`, `LANG=C`): `Ran 8 tests in 65.183s`, `OK`. A mutação local não rodou: o `forge-mutante` recusou por carga (load1/nproc 1.00, teto 0.75). Vale a prova do CI.

**Vermelho contra a base.** Não se aplica: o código de produção é o mesmo da base, então o vermelho deste teste é o do mutante acima.

**Ambiente e vacuidade (leitura do teste).**
- Repositórios temporários próprios, com o origin local e `gh` e `forge-check` falsos: sem rede, relógio ou ordem entre testes.
- O segundo commit é filho do primeiro, logo buscar o primeiro não traz o segundo: `assertFalse(self.le(t))` só muda se o corpo for lido.
- `assertTrue(self.le(s))` é o controle positivo: sem leitura nenhuma do parecer, o teste cai.
- A abertura do frontmatter (primeira linha diferente de `---`) segue coberta por `test_commit_fora_do_frontmatter_nao_conta_e_nada_le_os_prs`; o teste novo não a repete.
