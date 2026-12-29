---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-trocar-que-falha
commit: 2a224590f5e84fe12ef4f3452dc7f3e9eb0c4a9b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, a troca de texto que falha quando o trecho não existe (PR 1947)

A troca de texto dos testes convertidos falha quando o trecho não existe, com mensagem que diz qual, e nenhum teste mudou de sentido.

afrouxamento real: nenhum. Desfeita a conversão, a árvore sintática de `tests/test_forge.py` é a da base, salvo o import do apoio e 3 métodos em que a troca passou a ser feita no molde antes do `format`; os valores inseridos (sha e veredito) não contêm o trecho trocado, então o texto produzido é o mesmo. Nenhuma asserção saiu e nenhum valor esperado mudou.

- ci: 2a224590f5e84fe12ef4f3452dc7f3e9eb0c4a9b verde

No `gh pr checks 1947` desse head, só `bateria (espera parecer)` está pendente; os pulados são os de push na develop e a cobertura informativa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 trecho inexistente derruba o teste e diz qual | CT-01, CT-02 | ausente, vazio | passou |
| CA-2 as classes tocadas provam o mesmo de antes | CT-03, CT-04, CT-05 | n/a | passou |
| CA-3 nenhum controle mais fraco | CT-03 | n/a | passou |

## Cenários e resultado real
- CT-01: em cópia descartável, o trecho de uma chamada de `trocar` por classe recebeu um sufixo inexistente, nas 16 classes. Os 16 testes rodados caíram (rc=1), todos com `AssertionError: trocar: o trecho não existe no texto, a variante sairia igual ao original:` seguido do trecho estragado.
- CT-02: na mesma cópia, sem a guarda do trecho vazio cai `test_trecho_vazio_falha`; sem a do trecho ausente cai `test_trecho_ausente_falha_e_diz_qual` (`tests/trocar_texto.py`, as duas condições de `trocar`).
- CT-03: comparação da árvore sintática de `tests/test_forge.py`, base 3d2de63173ae840e8ab0d4c57adb44b810a2b003 contra o head, com cada `trocar(a, b, c, n)` desfeito em `a.replace(b, c, n)`: 38 chamadas em 16 classes, nenhum nó removido, só o import a mais e as 3 diferenças de ordem citadas acima.
- CT-04: `python3 -B -m unittest` com `test_trocar_texto` e as 16 classes tocadas de `test_forge`, no head: `Ran 299 tests in 478.793s`, `OK`.
- CT-05: os `.replace` que restam em `tests/test_forge.py` limpam uma saída, escapam um caminho, trocam valor opcional ou têm conferência do trecho antes; a afirmação do PR sobre as trocas de variante confere nesse arquivo.

## Vermelho antes do verde
`bin/forge-testes --vermelho 3d2de63173ae840e8ab0d4c57adb44b810a2b003 --modulos test_trocar_texto`, rc=0:

```
vermelho: base=3d2de63173ae head=2a224590f5e8 módulos=test_trocar_texto (restrito por --modulos)
revertidos à base: changelog.d/v052-trocar-que-falha.md, tests/trocar_texto.py
mantidos no HEAD: tests/test_forge.py, tests/test_trocar_texto.py
tests.test_trocar_texto.Trocar.test_trecho_ausente_falha_e_diz_qual · H=ok · B=erro · prova (API ausente)
tests.test_trocar_texto.Trocar.test_trecho_vazio_falha · H=ok · B=erro · prova (API ausente)
tests.test_trocar_texto.Trocar.test_troca_como_o_replace · H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=3
```

A mutação é a do CI (`mutação (specs do diff)` verde); o diff não toca linha de guarda de `bin/`, `hooks/` ou `.githooks/`.

## Não verificado
- A suíte inteira não foi rodada à mão: vale a do CI.
- Os outros arquivos de `tests/` ficam fora deste corte, como o PR declara.
