---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-quem-grava-texto
commit: add4c2d636a517c1e8e16fb4fec17cdef3683dca
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (PR 1539, corte C15, quem grava e envia o parecer, E1.2417)

Instância diferente da autora (E1.2405). Base `8027294d5ac2`, diff de 2 commits (6426b3fc, a linha nova e o texto encurtado; add4c2d6, a volta dos trechos protegidos por invariante).

## O que foi lido
- A linha nova, igual nos dois agentes, logo abaixo de "Commite o parecer na branch revisada" (`agents/qa-engineer.md:20`, `agents/security-engineer.md:17`): bate com o texto da E1.2405 (linha `Parecer:` do brief; sem o campo, o envio escrito no brief; conflito numa linha do relatório). O `agents/tech-lead.md` fica fora, como o pedido manda.
- O texto encurtado em volta, frase a frase contra a base, para conferir que não mudou o que os agentes dizem (o foco desta etapa). No `security-engineer` nada mudou de sentido: o "revisa o pipeline e a infra pelo lado da segurança" que saiu do item 4 já está no item 2 ("review de segurança de código, configuração, pipeline e infra"); "pela skill `qa-testing`" que saiu do `qa-engineer` segue carregada pelo frontmatter (`skills: qa-testing`). No `qa-engineer`, três trechos mudaram de sentido (A1 a A3).
- `tests/test_parecer_quem_grava_texto.py`: confere a linha uma vez por arquivo e a posição dela; texto de agente não tem comportamento a executar, e ler o texto é a prova possível aqui.
- `tests/mutantes/v049-parecer-quem-grava-texto.json`: um mutante por arquivo, `de` único em cada um.
- Orçamento (`docs/regras/orcamento.json`): `qa-engineer` com 3959 de 3962 caracteres, `security-engineer` com 6644 de 6645; o teto não mudou.

## Tamanho (H1)
Só texto de agente, teste, spec e fragmento; sem código de controle; um comportamento.

## Checagens por ferramenta (citadas, sem refazer)
- CI do head (run 49651889121, headSha add4c2d6): todos os checks concluídos e verdes fora `bateria (espera parecer)`, que espera os pareceres; `mutação (specs do diff)` da spec do PR passou.
- Rodado aqui: `python3 -E -s -m unittest tests.test_parecer_quem_grava_texto tests.test_orcamento_instrucao`, 13 testes, OK.

## Achados
- A1 (bloqueante) agents/qa-engineer.md:14 · "contrato da API não coberto" virou "contrato da API": o QA passa a automatizar todo o contrato, não só a lacuna. Muda o que o agente faz, contra o "sem mudar o que diz" do PR. Volte "não coberto" e corte os 9 caracteres que faltam em outra frase.
- A2 (recomendado) agents/qa-engineer.md:26 · "reporta e indica quem corrige" virou "reporta ao dono": antes o QA apontava quem corrige no relatório; agora parece mandar o defeito direto ao dono. Sugestão: "reporta e indica o dono".
- A3 (recomendado) agents/qa-engineer.md:3 · a descrição perdeu "a partir da especificação" e "planejar e escrever": é o texto que o Jarvis lê para delegar, e o "parte da especificação, sem o código" só ficou no corpo.

## Parecer
Reprovado por A1: a linha nova está certa e no lugar, e o CI do head está verde, mas o encurtamento mudou uma instrução do `qa-engineer` (o alcance da automação do contrato da API), e o PR declara que o texto ficou mais curto sem mudar o que diz. A correção é de uma frase; a margem do orçamento do `qa-engineer` é de 3 caracteres, então o autor precisa cortar em outro lugar sem mudar sentido. A2 e A3 não bloqueiam; vale corrigi-los na mesma volta, já que os arquivos são os mesmos. O `security-engineer` está sem mudança de sentido.

- ci: add4c2d636a517c1e8e16fb4fec17cdef3683dca verde
