---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-status-linha-filtrada
commit: c06808bdaf4bbb43cfec495d4d425f484a3fc41b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-23
---
# QA: v049-status-linha-filtrada (PR 1688, E1.3518)

Escopo lido: o diff de 1976c763d a c06808bda (4 arquivos; 4 linhas trocadas em `bin/forge-status`). Sem gatilho de segurança, tela ou contrato: sem E2E e sem acessibilidade.

Afrouxamento real: não. O filtro só ganhou caracteres (U+2028 e U+2029) e a linha inteira passou a ser filtrada; nenhum teste, mutante ou regra saiu.

- ci: c06808bdaf4bbb43cfec495d4d425f484a3fc41b verde
Lido nos check-runs do sha: `bateria (suíte verde, falta parecer)`, as 10 partes da suíte, `mutação` e `catraca` com sucesso.

## Achados
- A1 (recomendado) bin/forge-status:216 · já existia e o PR declara: nome de pedido com byte fora do UTF-8 sai com 1 (UnicodeEncodeError) e sem nenhuma linha, contra "sai sempre com 0". Reproduzido igual na base e no head.

## Critério → teste → resultado
| Critério (E1.3518) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque pelo nome do arquivo cai na base e passa no head | `test_nome_do_arquivo_sai_sem_controle` | ESC com OSC, U+202E | passou (base: falha) |
| Ataque pelo título da seção | `test_titulo_da_secao_sai_sem_controle` | ESC com OSC, U+202E | passou (base: falha) |
| Ataque por quebra de linha | `test_quebra_de_linha_no_nome_nao_vira_segunda_linha` | toda quebra do `splitlines` | passou (base: falha) |
| Corte de 60 só na frase | `test_corte_de_60_so_na_frase_do_historico` | frase de 61, nome de 83 | passou (passa na base: fixa o que já havia) |
| Quadro comum: saída igual byte a byte | comparação base x head (abaixo) | `--max` 1, 3 e 100; CRLF | passou |
| 5 mutantes mortos | log do job de mutação | n/a | 5 de 5 |

## Resultado real

**Vermelho antes do verde** (`forge-testes --vermelho 1976c763d --modulos test_forge_status`; head 36aedccbb, o código de c06808bda mais o parecer de review):

```
vermelho: base=1976c763dbc9 head=36aedccbb60e módulos=test_forge_status (restrito por --modulos)
revertidos à base: bin/forge-status, changelog.d/v049-status-linha-filtrada.md, docs/reviews/v049-status-linha-filtrada.md
mantidos no HEAD: tests/mutantes/v049-status-linha-filtrada.json, tests/test_forge_status.py
tests.test_forge_status.Status.test_nome_do_arquivo_sai_sem_controle · H=ok · B=falha · prova (asserção)
tests.test_forge_status.Status.test_quebra_de_linha_no_nome_nao_vira_segunda_linha · H=ok · B=falha · prova (asserção)
tests.test_forge_status.Status.test_titulo_da_secao_sai_sem_controle · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=13; prova (asserção)=3
```

`python3 -m unittest tests.test_forge_status`: 16 testes, OK.

**Mutação**, lida no log do CI (job 158886517399; não rodada à mão):

```
base=1976c763dbc9ee43b576876c1aa67b26d39461fc mb=1976c763dbc9ee43b576876c1aa67b26d39461fc rev=759cbee1e209f644bbe4f1168a6fecf3fcb1e3a7
forge-mutante: pedido=v049-status-linha-filtrada rev=759cbee1e209 spec=38b408f47b94b9fc62002dac7df8028095ddbfa4d7d426031eb4ebd0c5190503
M1 · morreu · bin/forge-status:79
M2 · morreu · bin/forge-status:79
M3 · morreu · bin/forge-status:54
M4 · morreu · bin/forge-status:78
M5 · morreu · bin/forge-status:79
```

As três linhas de guarda mudadas (54, 78 e 79) têm mutante; `forge-mutante --cobertura --base 1976c763d` não listou condição descoberta.

**Byte a byte** (`forge-status` da base contra o do head, `--max` 1, 3 e 100): saída e código iguais num quadro comum com acentos e travessão, com CRLF, com frase de 100, com tab na frase, neste repositório e no quadro real da raiz dos pedidos (101 linhas em `--max 100`).

**Diferenças esperadas, fora do quadro comum:**
- Título de seção com emoji composto (U+200D) sai separado em dois; a base o mantinha inteiro, porque o título não passava pelo filtro. O caractere já estava na classe filtrada.
- U+2028 e U+2029 na frase do histórico, que a base imprimia crus, saem como espaço.

**Limites:** U+061C e U+2060 no nome seguem passando, na base e no head; o A2 de `docs/security/v049-status-sem-controle-bidi.md` já os registra, sem achado novo aqui. Não rodei a suíte inteira nem os mutantes na máquina (G3).

## Bugs
Só o A1, de severidade baixa, anterior ao PR: vira cartão (`R-QA`), sem arquivo em `docs/qa/bugs/` porque a entrega desta etapa é só o parecer.
