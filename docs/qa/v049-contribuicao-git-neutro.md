---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-contribuicao-git-neutro
commit: e10aebd39d220cdddfbc91cb16cf7b795efd8563
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049-contribuicao-git-neutro

Etapa E1.3847, PR 1722. Quem testou não escreveu o código. Aprovado, sem achados no diff.

- ci: e10aebd39d220cdddfbc91cb16cf7b795efd8563 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A leitura do diff fica no próprio repositório | `test_diff_limpo_passa_sem_sair_do_repositorio` | configuração fora do padrão | passou |
| Segredo no diff segue barrado, com arquivo, linha e sem o valor | `test_segredo_ao_lado_segue_barrado_no_arquivo_e_na_linha` | valor nunca impresso | passou |
| Envio comum: mesmos achados e mesmo código | comparação base contra head (abaixo) | arquivo apagado, binário, nome com acento, `.env.example`, marca de exemplo | passou |
| Falha do git na leitura que o diff muda reprova | falha injetada (abaixo) | leitura interrompida | passou |

## Cenários e resultado real
**Envio comum.** Script da base contra o do head, num repositório descartável com segredo, caminho pessoal, `.env`, `.env.example`, arquivo binário, nome com acento, arquivo apagado, linha com a marca de exemplo e submódulo. Na configuração padrão a saída é idêntica: os mesmos 5 achados e código 1 nos dois. Com outras configurações de diff e de cor na cópia, base e head seguem iguais entre si, salvo na que este PR muda: ali o head dá o mesmo resultado da configuração padrão, e a base lia também conteúdo que não vai no PR.

**Falha do git no meio da leitura.** Com a leitura das linhas adicionadas interrompida (git devolvendo 128), o script sai com 128, na base e no head; o passo do CI reprova com qualquer código diferente de zero. O diff não mexe no tratamento de falha.

**O teste cai pelo motivo certo sem o conserto.** Sim: os dois casos falham por asserção contra a base. A montagem é conferida pelo próprio teste, que antes exige que o git sem a proteção faça o que a proteção impede.

```
vermelho: base=5b9de9bec049 head=d4eb8c08501d módulos=test_contribuicao_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-contribuicao-git-neutro.md, docs/reviews/v049-contribuicao-git-neutro.md, docs/security/v049-contribuicao-git-neutro.md, scripts/verificar-contribuicao.sh
mantidos no HEAD: tests/mutantes/v049-contribuicao-git-neutro.json, tests/test_contribuicao_git_neutro.py
tests.test_contribuicao_git_neutro.LeituraDoDiff.test_diff_limpo_passa_sem_sair_do_repositorio · H=ok · B=falha · prova (asserção)
tests.test_contribuicao_git_neutro.LeituraDoDiff.test_segredo_ao_lado_segue_barrado_no_arquivo_e_na_linha · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=2
```

O `head` da saída é o topo da branch, que sobre o `commit:` só soma os pareceres de review e de segurança.

**Mutação.** A única linha de guarda mudada (`scripts/verificar-contribuicao.sh:40`) tem mutante declarado em `tests/mutantes/v049-contribuicao-git-neutro.json`; `bin/forge-mutante --cobertura` a dá como coberta. A rodada é a do CI, no check `mutação (specs do diff)` do `commit:`, verde (run 51584236332). Não rodei mutante à mão.

**Local.** `python3 -m unittest tests.test_contribuicao_git_neutro tests.test_pre_push_segredo`: 12 testes, OK. A suíte inteira ficou no CI.

**Afrouxamento real: não.** Padrões procurados, exceções e código de saída são os mesmos; a opção nova fixa o padrão do git, e o mapa de `bin/forge-testes` só ganha um módulo.
