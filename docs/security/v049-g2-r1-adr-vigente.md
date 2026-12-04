---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r1-adr-vigente
commit: 7819d4ac2bd37f85da7b9634535fb02dade46b0a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1190, R1 do G2: ADR 0019 vigente)

E1.257. Diff contra a `develop` (`cc4aec78`): `docs/adr/0019-parecer-como-status.md` (linhas 3 e 102, só a linha `Estado` da ADR e a da Emenda S1) e o fragmento `changelog.d/v049-g2-r1-adr-vigente.md`. Nenhum código, hook, workflow, `tests/config.json` nem `conformidade.json` tocado.

## Gatilhos
Gatilhos: controle do Forge (estado da ADR do portão de pareceres, só texto)

## Conclusão
- **A vigência não adianta nenhum ponto do G2.** As duas linhas trocadas mantêm, literalmente, "cada ponto vale a partir do PR do item do corte que traz o código" e "nada se libera por este texto" (`docs/adr/0019-parecer-como-status.md:3` e `:102`), e acrescentam "Vigente não adianta nenhum ponto". Nenhum código lê o estado desta ADR: a busca por `adr/0019` e `0019-parecer` em `bin/`, `hooks/`, `.github/` e `tests/` só acha `tests/test_forge.py:8557` (nota de squash de 29/11, que segue intacta). Os portões continuam sendo os de código (ADR 0004, ADR 0008 seção 3, `vigentes` em `bin/forge_pareceres.py`), que este PR não muda.
- **Não afrouxa controle.** Nenhum trecho de `invariantes` cita as frases removidas ("Estado: proposta (G2", "Estado da emenda: proposta"); o texto antigo continua dentro das linhas novas como registro.
- **A condição de vigência é verdadeira.** O parecer citado (`docs/security/v049-g2-s1-adr.md`, `parecer: aprovado`, commit do parecer `7b94372d`) é ancestral do head; o modelo de ameaças tem a seção 9 com M9.2, M9.3 e M20.2 e os casos C24, C25 e C26 (`docs/security/ameacas/g2-parecer-status.md:115-127`, `:157-159`, `:179-201`). Essas mitigações seguem abertas até os cortes C1, C3 e C14; a vigência não as dá por cumpridas.
- CI do head `7819d4ac` (`gh pr checks 1190`): todos os jobs verdes; o único pendente é `bateria (espera parecer)`, que espera este parecer.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff (dois arquivos de texto, sem segredo). Varredores de segredo, de workflow e SAST ausentes do PATH: lacuna registrada, sem efeito num diff só de documentação.
