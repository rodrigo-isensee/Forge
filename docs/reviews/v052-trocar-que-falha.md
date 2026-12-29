---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-trocar-que-falha
commit: 2a224590f5e84fe12ef4f3452dc7f3e9eb0c4a9b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, a troca de texto que falha quando o trecho não existe (PR 1947, E900.725)

- ci: 2a224590f5e84fe12ef4f3452dc7f3e9eb0c4a9b verde

## Parecer
**Aprovado, sem achados.** A troca falha com o trecho ausente ou vazio, e nenhum teste convertido mudou de sentido.

afrouxamento real: não. Nenhuma asserção nem valor esperado sai ou muda, e nenhum teste é pulado. O apoio só acrescenta uma falha onde o `str.replace` seguia em silêncio. Catraca, configuração dos testes e código de controle não estão no diff.

### Cada linha convertida mantém o texto de antes?
Sim. A conferência foi mecânica: na árvore sintática do head, cada `trocar(a, b, c[, n])` voltou a ser `a.replace(b, c[, n])`, e o resultado foi comparado com o arquivo da base (3d2de6317).

- São 38 chamadas convertidas. Fora a linha do `import`, sobram 3 diferenças; todo o resto é idêntico, inclusive espaços, caracteres invisíveis e o limite de trocas.
- As 3 estão em `ForgeCheck`: a troca da branch passou para antes do `.format`. O texto final é o mesmo: o modelo tem `melhoria/x` uma vez, os valores formatados (um sha e `aprovado`) não o contêm, e o texto novo não tem chaves. A ordem nova confere o trecho no próprio modelo.

### As duas guardas pedem mutante declarado?
Não. A regra (`skills/qa-testing/SKILL.md`, "Mutantes declarados nos pedidos de controle") alcança `bin/`, `hooks/`, `.githooks/` e `tests/catraca.py`, e a catraca deixa de fora os testes que não são protegidos. O `tests/trocar_texto.py` é apoio de teste, e o `forge-check classe` dá classe T ao diff.

O `bin/forge-mutante --cobertura` lista as duas condições como `sem mutante` (saída 1), porque analisa todo Python do diff, sem separar o código de controle. Aqui a lista informa e não barra.

A prova existe mesmo assim. Com cada guarda neutralizada em memória, cai o teste dela:

| Guarda | Teste que cai |
|---|---|
| `tests/trocar_texto.py:11` (trecho vazio) | `test_trecho_vazio_falha` |
| `tests/trocar_texto.py:13` (trecho ausente) | `test_trecho_ausente_falha_e_diz_qual` |
| nenhuma (controle) | nenhum |

### Os `str.replace` que ficaram
Lidos os que restam em `tests/test_forge.py`: limpam uma saída, escapam um caminho, trocam um valor opcional ou têm a conferência do trecho antes. O de `_poststart` serve também ao modelo de projeto, e a presença da URL no comando do Forge é conferida em outro teste da mesma classe. Combina com o que o PR declara.

### Testes e CI
- `tests/test_trocar_texto.py` e 15 das 16 classes tocadas, no head: 239 testes, OK.
- Da 16.ª, `ForgeCheck`, só os 3 testes convertidos: OK. A classe inteira fica com a suíte do CI.
- CI do head: concluído e verde, com as 10 partes da suíte, a instalação, a mutação e a catraca. Só resta pendente `bateria (espera parecer)`, que espera os pareceres.
