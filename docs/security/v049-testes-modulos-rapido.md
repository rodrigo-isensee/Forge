---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-modulos-rapido
commit: 71c88ed2b631d061dfc87babe27f0db0d83c87e5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1188, E1.226 / E1.235)

Escopo: `bin/forge-testes` decide o plano do envio local (`modulos_do_teste`); a pergunta é se o atalho por substring e os caches podem encolher o plano (teste que deveria rodar e não roda). Diff lido: `bin/forge-testes:469-524`, `tests/test_forge_testes.py` (classe `PlanoSemVarreduraQuadratica`), as duas specs de mutantes e o fragmento do changelog.

## Gatilhos
Gatilhos: controle do Forge (seleção dos testes do envio local, `bin/forge-testes`).

## Análise
- **Atalho por substring** (`bin/forge-testes:488`): as duas alternativas da regex de `cita_o_nome` (`bin/forge-testes:490`) contêm `re.escape(modulo)` literal, então todo casamento contém `modulo` como substring; `modulo not in texto` só descarta o texto que nunca casaria. Não encolhe o plano.
- **Casamento cru antes do `so_codigo`** (`bin/forge-testes:492`): o `so_codigo` troca só caracteres não brancos de comentário e docstring por espaço; não cria aspas nem identificador, e o vizinho do nome fora do trecho apagado é fim de linha (comentário) ou aspas (docstring), então o lookbehind `(?<!\w)` e o lookahead `(?!py\b)` não passam a casar no texto apagado. Exigir o casamento cru é redundante, nunca restritivo.
- **Caches** (`bin/forge-testes:476`, `:518`): `varre_a_pasta_de_testes` e `importados` são funções puras do texto, com a chave sendo o próprio conteúdo; arquivo mudado é chave nova, sem resultado velho. `importados` passa a devolver `frozenset`, então o resultado em cache não é mutável pelo único chamador (`bin/forge-testes:543`).
- **Prova de não encolher:** `test_o_plano_de_tocados_reais_e_o_mesmo_da_varredura_antiga` compara o plano novo com o das três funções antigas em seis módulos reais de `tests/`; a spec `tests/mutantes/v049-testes-modulos-rapido-2.json` declara a condição invertida e o sem cache. O CI do head (suíte inteira nas 10 partes, bateria, instalação, catraca) está verde; o único pendente é `bateria (espera parecer)`, que espera os pareceres.
- O CI do PR continua rodando a suíte inteira; um plano local menor não chegaria à `develop` sem passar por ele.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Mutante e teste local não rodaram: carga da máquina em 31 (limite do brief: abaixo de 8); vale o CI do head. Sem varredura de segredos: o diff não toca configuração nem credencial.
